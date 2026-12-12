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
        self._embed_ok = True
        self.calls = 0

    def stream(self, messages, max_tokens=300, temperature=0.4):
        self.calls += 1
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
