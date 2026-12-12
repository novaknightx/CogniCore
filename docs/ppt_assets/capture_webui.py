import os
import sys
import time
import threading
import subprocess
import tempfile
import requests
from http.server import ThreadingHTTPServer

ROOT = r"C:\Users\dudea\cognitiveOS"
sys.path.insert(0, ROOT)
import web

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
OUT_DIR = os.path.join(ROOT, "docs", "ppt_assets")


def main():
    os.chdir(ROOT)
    srv = ThreadingHTTPServer(("127.0.0.1", 8099), web.create_app())
    t = threading.Thread(target=srv.serve_forever, daemon=True)
    t.start()
    time.sleep(0.8)

    # Trigger one real chat turn so /why and current session are populated
    try:
        r = requests.post(
            "http://127.0.0.1:8099/api/chat",
            json={"message": "What is overfitting in machine learning?", "deep": False},
            timeout=30,
        )
        print("Chat API status:", r.status_code)
    except Exception as e:
        print("Chat API note:", e)

    for tab, fname in [
        ("why", "webui_chat_why.png"),
        ("flow", "webui_brain_flow.png"),
        ("memory", "webui_memory.png"),
        ("notes", "webui_notes_bench.png"),
    ]:
        out = os.path.join(OUT_DIR, fname)
        url = f"http://127.0.0.1:8099/?tab={tab}"
        with tempfile.TemporaryDirectory() as udir:
            subprocess.run(
                [
                    EDGE,
                    "--headless=new",
                    "--disable-gpu",
                    "--hide-scrollbars",
                    "--virtual-time-budget=2500",
                    f"--user-data-dir={udir}",
                    "--window-size=1366,768",
                    f"--screenshot={out}",
                    url,
                ],
                check=True,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
            )
        print("Captured:", out)

    srv.shutdown()


if __name__ == "__main__":
    main()
