"""Local Web UI server for CogniCore (zero external web framework dependencies)."""
import argparse
import base64
import glob
import json
import os
import re
import threading
import time
import uuid
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from cos.engine import CogniCore

ROOT = os.path.dirname(os.path.abspath(__file__))
HTML_PATH = os.path.join(ROOT, "web", "index.html")
SAFE_NAME = re.compile(r"^[A-Za-z0-9_-]{1,48}$")
SAFE_UPLOAD = re.compile(r"^[A-Za-z0-9._-]{1,80}\.(txt|md|pdf)$", re.I)


def _load_json(filename):
    path = os.path.join(ROOT, filename)
    if not os.path.exists(path):
        return None
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def create_app(cos=None):
    """Build an HTTP handler bound to a CogniCore instance."""
    engine = cos or CogniCore()
    lock = threading.Lock()
    sem_on = engine.semantic_memory()
    cfg_path = os.path.join(ROOT, "data", "provider_config.json")

    def _load_provider_cfg():
        if not os.path.exists(cfg_path):
            return
        try:
            with open(cfg_path, "r", encoding="utf-8") as f:
                c = json.load(f)
            engine.llm.configure(
                provider=c.get("provider", "ollama"),
                model=c.get("model") or engine.llm.model,
                api_key=c.get("api_key", ""),
                base_url=c.get("base_url", ""),
            )
        except Exception:
            pass

    _load_provider_cfg()

    class Handler(BaseHTTPRequestHandler):
        protocol_version = "HTTP/1.1"

        def log_message(self, fmt, *args):
            pass

        def _send_json(self, data, status=200):
            body = json.dumps(data).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def _read_json(self):
            length = int(self.headers.get("Content-Length", "0"))
            raw = self.rfile.read(length) if length else b"{}"
            return json.loads(raw.decode("utf-8"))

        def _snapshot(self):
            kb_files = sorted(
                os.path.basename(p)
                for p in glob.glob(os.path.join(engine.knowledge.folder, "*.txt"))
                + glob.glob(os.path.join(engine.knowledge.folder, "*.md"))
                + glob.glob(os.path.join(engine.knowledge.folder, "*.pdf"))
            )
            return {
                "model": engine.llm.model,
                "provider": engine.llm.provider,
                "has_key": bool(engine.llm.api_key),
                "base_url": engine.llm.base_url,
                "local_models": engine.llm.list_local_models(),
                "embed_model": engine.llm.embed_model,
                "semantic_memory": sem_on,
                "profile": engine.memory.get_profile(),
                "counts": engine.memory.counts(),
                "facts": engine.memory.listing("fact", 12),
                "lessons": engine.memory.listing("lesson", 12),
                "fact_items": engine.memory.list_items("fact", 12),
                "lesson_items": engine.memory.list_items("lesson", 12),
                "insight_items": engine.memory.list_items("insight", 8),
                "episodes": engine.memory.listing("episode", 8),
                "knowledge_files": kb_files,
                "knowledge_chunks": len(engine.knowledge.chunks),
                "sessions": engine.memory.list_sessions(),
                "bench": _load_json("bench_results.json"),
                "eval": _load_json("eval_results.json"),
                "router_eval": _load_json("router_eval_results.json"),
                "retrieval_eval": _load_json("retrieval_eval_results.json"),
                "ablation": _load_json("ablation_results.json"),
                "learning_eval": _load_json("learning_eval_results.json"),
                "history": engine.memory.get_history(20),
            }

        def do_GET(self):
            req_path = self.path.split("?", 1)[0]
            if req_path in ("/", "/index.html"):
                with open(HTML_PATH, "rb") as f:
                    body = f.read()
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
            if self.path == "/api/status":
                self._send_json(self._snapshot())
                return
            if self.path.startswith("/api/sessions/"):
                sid = self.path.split("/api/sessions/", 1)[1].strip()
                with lock:
                    msgs = engine.memory.get_messages(sid)
                    engine.history = [{"role": m["role"], "content": m["content"]} for m in msgs[-8:]]
                self._send_json({"session_id": sid, "messages": msgs})
                return
            if self.path == "/api/export":
                with lock:
                    payload = engine.memory.export_json()
                body = json.dumps(payload, indent=2).encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Disposition", 'attachment; filename="cognitiveos_memory_backup.json"')
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
            self._send_json({"error": "Not found"}, 404)

        def do_POST(self):
            try:
                data = self._read_json()
            except Exception:
                self._send_json({"error": "Invalid JSON"}, 400)
                return

            if self.path == "/api/chat":
                msg = (data.get("message") or "").strip()
                deep = bool(data.get("deep", False))
                compare = bool(data.get("compare", False))
                sid = (data.get("session_id") or "").strip()
                if not msg:
                    self._send_json({"error": "Empty message"}, 400)
                    return

                self.send_response(200)
                self.send_header("Content-Type", "text/event-stream; charset=utf-8")
                self.send_header("Cache-Control", "no-cache")
                self.send_header("Connection", "close")
                self.end_headers()
                self.close_connection = True

                with lock:
                    self.wfile.write(f"data: {json.dumps({'type': 'stage', 'step': 'routing', 'label': 'Routing intent & searching memory/notes...'})}\n\n".encode("utf-8"))
                    self.wfile.flush()
                    parts = []
                    sent_gen_stage = False
                    for piece in engine.ask(msg, deep=deep):
                        if not sent_gen_stage:
                            sent_gen_stage = True
                            self.wfile.write(f"data: {json.dumps({'type': 'stage', 'step': 'streaming', 'label': 'Synthesizing response...'})}\n\n".encode("utf-8"))
                            self.wfile.flush()
                        parts.append(piece)
                        chunk = f"data: {json.dumps({'type': 'token', 'text': piece})}\n\n".encode("utf-8")
                        self.wfile.write(chunk)
                        self.wfile.flush()
                    ans_text = "".join(parts).strip()
                    tr_snap = dict(engine.trace)
                    if sid:
                        engine.memory.add_message(sid, "user", msg, title_hint=msg)
                        engine.memory.add_message(sid, "assistant", ans_text, trace=tr_snap)
                    done = {
                        "type": "done",
                        "trace": tr_snap,
                        "can_feedback": engine.last_episode is not None,
                        "episode_id": engine.last_episode,
                        "state": self._snapshot(),
                    }
                    self.wfile.write(f"data: {json.dumps(done)}\n\n".encode("utf-8"))
                    self.wfile.flush()
                    if compare:
                        pt0 = time.time()
                        for piece in engine.plain_ask(msg):
                            chunk = f"data: {json.dumps({'type': 'plain_token', 'text': piece})}\n\n".encode("utf-8")
                            self.wfile.write(chunk)
                            self.wfile.flush()
                        pdone = {"type": "plain_done", "total": round(time.time() - pt0, 2)}
                        self.wfile.write(f"data: {json.dumps(pdone)}\n\n".encode("utf-8"))
                        self.wfile.flush()
                return

            if self.path == "/api/feedback":
                q = (data.get("question") or "").strip()
                a = (data.get("answer") or "").strip()
                good = bool(data.get("good"))
                reason = (data.get("reason") or "").strip()
                ep_id = data.get("episode_id")
                with lock:
                    msg = engine.learner.feedback(ep_id or engine.last_episode, q, a, good, reason)
                self._send_json({"message": msg, "state": self._snapshot()})
                return

            if self.path == "/api/profile":
                key = (data.get("key") or "").strip().lower()
                val = (data.get("value") or "").strip()
                if key not in ("name", "goal", "style") or not val:
                    self._send_json({"error": "Invalid profile update"}, 400)
                    return
                with lock:
                    engine.memory.set_profile(key, val)
                self._send_json({"state": self._snapshot()})
                return

            if self.path == "/api/sessions":
                sid = str(uuid.uuid4())[:8]
                with lock:
                    engine.memory.create_session(sid, title="New Chat")
                    engine.history = []
                self._send_json({"session_id": sid, "state": self._snapshot()})
                return

            if self.path == "/api/sessions/delete":
                sid = (data.get("session_id") or "").strip()
                if not sid:
                    self._send_json({"error": "Missing session_id"}, 400)
                    return
                with lock:
                    engine.memory.delete_session(sid)
                    engine.history = []
                self._send_json({"state": self._snapshot()})
                return

            if self.path == "/api/knowledge/upload":
                fname = os.path.basename((data.get("filename") or "").strip())
                b64 = data.get("data_b64") or ""
                if not SAFE_UPLOAD.match(fname) or not b64:
                    self._send_json({"error": "Upload a .txt, .md, or .pdf file with valid filename"}, 400)
                    return
                try:
                    raw = base64.b64decode(b64)
                except Exception:
                    self._send_json({"error": "Invalid file encoding"}, 400)
                    return
                if len(raw) > 10 * 1024 * 1024:
                    self._send_json({"error": "File too large (max 10 MB)"}, 400)
                    return
                os.makedirs(engine.knowledge.folder, exist_ok=True)
                target = os.path.join(engine.knowledge.folder, fname)
                with lock:
                    with open(target, "wb") as f:
                        f.write(raw)
                    engine.knowledge.reload()
                self._send_json({"saved": fname, "state": self._snapshot()})
                return

            if self.path == "/api/knowledge":
                name = (data.get("name") or "").strip()
                content = (data.get("content") or "").strip()
                if not SAFE_NAME.match(name) or not content:
                    self._send_json({"error": "Use alphanumeric/dash/underscore name and non-empty content"}, 400)
                    return
                os.makedirs(engine.knowledge.folder, exist_ok=True)
                target = os.path.join(engine.knowledge.folder, f"{name}.txt")
                with lock:
                    with open(target, "w", encoding="utf-8") as f:
                        f.write(content + "\n")
                    engine.knowledge.reload()
                self._send_json({"saved": f"{name}.txt", "state": self._snapshot()})
                return

            if self.path == "/api/memory/delete":
                mid = data.get("id")
                if not isinstance(mid, int):
                    self._send_json({"error": "Invalid memory id"}, 400)
                    return
                with lock:
                    engine.memory.delete(mid)
                self._send_json({"state": self._snapshot()})
                return

            if self.path == "/api/import":
                with lock:
                    count = engine.memory.import_json(data)
                self._send_json({"imported": count, "state": self._snapshot()})
                return

            if self.path == "/api/consolidate":
                with lock:
                    created = engine.learner.consolidate(engine.llm)
                self._send_json({"created": created, "state": self._snapshot()})
                return

            if self.path == "/api/quiz":
                fname = os.path.basename((data.get("filename") or "").strip())
                count = int(data.get("count") or 3)
                focus = (data.get("focus") or "").strip()
                if not fname:
                    self._send_json({"error": "Missing filename"}, 400)
                    return
                with lock:
                    questions = engine.generate_quiz(fname, count=max(1, min(count, 5)), focus=focus)
                self._send_json({"filename": fname, "questions": questions})
                return

            if self.path == "/api/quiz/record":
                fname = os.path.basename((data.get("filename") or "").strip())
                topic = (data.get("topic") or "").strip()
                correct = bool(data.get("correct", True))
                if topic:
                    with lock:
                        engine.learner.record_quiz(fname, topic, correct)
                self._send_json({"recorded": True, "state": self._snapshot()})
                return

            if self.path == "/api/visual":
                q = (data.get("question") or "").strip()
                a = (data.get("answer") or "").strip()
                if not q:
                    self._send_json({"error": "Missing question"}, 400)
                    return
                with lock:
                    visual = engine.generate_visual(q, a)
                self._send_json({"visual": visual})
                return

            if self.path == "/api/provider":
                provider = (data.get("provider") or "ollama").strip().lower()
                if provider in ("openai", "custom"):
                    provider = "custom"
                model = (data.get("model") or "").strip()
                base_url = (data.get("base_url") or "").strip()
                api_key = data.get("api_key")
                if provider not in ("ollama", "custom", "gemini"):
                    self._send_json({"error": "Unsupported provider"}, 400)
                    return
                if not model:
                    self._send_json({"error": "Model name is required"}, 400)
                    return
                with lock:
                    new_key = engine.llm.api_key if (api_key is None or api_key == "") else str(api_key).strip()
                    if data.get("clear_key"):
                        new_key = ""
                    engine.llm.configure(provider=provider, model=model, api_key=new_key, base_url=base_url)
                    os.makedirs(os.path.dirname(cfg_path), exist_ok=True)
                    with open(cfg_path, "w", encoding="utf-8") as f:
                        json.dump({"provider": provider, "model": model, "api_key": new_key, "base_url": base_url}, f, indent=2)
                self._send_json({"saved": True, "state": self._snapshot()})
                return

            if self.path == "/api/forget":
                with lock:
                    engine.memory.clear()
                self._send_json({"state": self._snapshot()})
                return

            self._send_json({"error": "Not found"}, 404)

    return Handler


def main():
    parser = argparse.ArgumentParser(description="CogniCore Local Web UI")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument("--no-open", action="store_true")
    args = parser.parse_args()

    print("Starting CogniCore Web UI...")
    cos = CogniCore()
    server = ThreadingHTTPServer(("127.0.0.1", args.port), create_app(cos))
    url = f"http://127.0.0.1:{args.port}"
    print(f"CogniCore running at {url}  (Ctrl+C to stop)")
    if not args.no_open:
        threading.Timer(0.6, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
