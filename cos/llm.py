"""Thin Ollama client: streaming chat + embeddings. Strips <think> blocks."""
import json
import requests

HOST = "http://localhost:11434"
MODEL = "qwen3:1.7b"
EMBED_MODEL = "nomic-embed-text"


class ThinkFilter:
    """Removes <think>...</think> even when tags are split across chunks."""
    OPEN, CLOSE = "<think>", "</think>"

    def __init__(self):
        self.buf, self.in_think = "", False

    def feed(self, piece):
        self.buf += piece
        out = ""
        while True:
            if not self.in_think:
                i = self.buf.find(self.OPEN)
                if i == -1:
                    keep = 0
                    for n in range(min(len(self.OPEN) - 1, len(self.buf)), 0, -1):
                        if self.OPEN.startswith(self.buf[-n:]):
                            keep = n
                            break
                    out += self.buf[:len(self.buf) - keep]
                    self.buf = self.buf[len(self.buf) - keep:]
                    return out
                out += self.buf[:i]
                self.buf = self.buf[i + len(self.OPEN):]
                self.in_think = True
            else:
                i = self.buf.find(self.CLOSE)
                if i == -1:
                    self.buf = self.buf[-(len(self.CLOSE) - 1):]
                    return out
                self.buf = self.buf[i + len(self.CLOSE):].lstrip()
                self.in_think = False

    def flush(self):
        return "" if self.in_think else self.buf


class LLM:
    def __init__(self, model=MODEL, host=HOST, embed_model=EMBED_MODEL):
        self.model, self.host, self.embed_model = model, host, embed_model
        self.provider = "ollama"
        self.api_key = ""
        self.base_url = ""
        self._embed_ok = True
        self.calls = 0

    def configure(self, provider="ollama", model=None, api_key="", base_url=""):
        self.provider = (provider or "ollama").strip().lower()
        if model:
            self.model = model.strip()
        if api_key is not None:
            self.api_key = api_key.strip()
        if base_url is not None:
            self.base_url = base_url.strip().rstrip("/")

    def list_local_models(self):
        try:
            r = requests.get(f"{self.host}/api/tags", timeout=4)
            r.raise_for_status()
            return [m["name"] for m in r.json().get("models", []) if "embed" not in m["name"].lower()]
        except Exception:
            return [self.model]

    def stream(self, messages, max_tokens=300, temperature=0.4):
        self.calls += 1
        if self.provider in ("openai", "custom"):
            yield from self._stream_openai(messages, max_tokens=max_tokens, temperature=temperature)
            return
        if self.provider == "gemini":
            yield from self._stream_gemini(messages, max_tokens=max_tokens, temperature=temperature)
            return
        payload = {
            "model": self.model, "messages": messages, "stream": True,
            "think": False, "keep_alive": "30m",
            "options": {"num_predict": max_tokens, "temperature": temperature, "num_ctx": 2048},
        }
        try:
            r = requests.post(f"{self.host}/api/chat", json=payload, stream=True, timeout=300)
            r.raise_for_status()
        except Exception as e:
            yield f"[Cannot reach Ollama: {e}. Is it running? Try: ollama list]"
            return
        flt = ThinkFilter()
        for line in r.iter_lines():
            if not line:
                continue
            d = json.loads(line)
            out = flt.feed(d.get("message", {}).get("content", ""))
            if out:
                yield out
            if d.get("done"):
                break
        tail = flt.flush()
        if tail:
            yield tail

    def _stream_openai(self, messages, max_tokens=300, temperature=0.4):
        if not self.api_key:
            yield "[API key missing — click 'Change model' in the bottom-left corner to add your key.]"
            return
        base = self.base_url or "https://api.openai.com/v1"
        try:
            r = requests.post(
                f"{base}/chat/completions",
                headers={"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"},
                json={"model": self.model, "messages": messages, "max_tokens": max_tokens, "temperature": temperature, "stream": True},
                stream=True, timeout=90,
            )
            r.raise_for_status()
            for raw in r.iter_lines():
                if not raw:
                    continue
                line = raw.decode("utf-8", "ignore")
                if not line.startswith("data:"):
                    continue
                data_str = line[5:].strip()
                if data_str == "[DONE]":
                    break
                d = json.loads(data_str)
                delta = (d.get("choices") or [{}])[0].get("delta", {}).get("content", "")
                if delta:
                    yield delta
        except Exception as e:
            yield f"[Cloud API error ({self.model}): {e}]"

    def _stream_gemini(self, messages, max_tokens=300, temperature=0.4):
        if not self.api_key:
            yield "[Gemini API key missing — click 'Change model' in the bottom-left corner to add your key.]"
            return
        sys_parts = [m["content"] for m in messages if m.get("role") == "system"]
        contents = [
            {"role": "model" if m.get("role") == "assistant" else "user", "parts": [{"text": m.get("content", "")}]}
            for m in messages if m.get("role") != "system"
        ]
        body = {"contents": contents, "generationConfig": {"maxOutputTokens": max_tokens, "temperature": temperature}}
        if sys_parts:
            body["systemInstruction"] = {"parts": [{"text": "\n".join(sys_parts)}]}
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent?key={self.api_key}"
        try:
            r = requests.post(url, json=body, timeout=90)
            r.raise_for_status()
            cands = r.json().get("candidates") or []
            parts = ((cands[0].get("content") or {}).get("parts") or []) if cands else []
            text = "".join(p.get("text", "") for p in parts)
            if text:
                yield text
        except Exception as e:
            yield f"[Gemini API error ({self.model}): {e}]"

    def complete(self, messages, **kw):
        return "".join(self.stream(messages, **kw)).strip()

    def embed(self, text):
        if not self._embed_ok:
            return None
        try:
            r = requests.post(f"{self.host}/api/embed",
                              json={"model": self.embed_model, "input": text, "keep_alive": "30m"},
                              timeout=30)
            r.raise_for_status()
            return r.json()["embeddings"][0]
        except Exception:
            self._embed_ok = False
            return None
