"""Offline unit & integration tests for CogniCore (no live Ollama required)."""
import base64
import json
import os
import tempfile
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer

from cos import brain
from cos.classifier import SoftmaxClassifier
from cos.controller import Controller
from cos.engine import CogniCore
from cos.knowledge import Knowledge, _chunk_pdf_text
from cos.memory import Memory
from cos.redact import redact
import web


class CogniCoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.db_path = os.path.join(self.tmp.name, "test.db")
        self.kb_dir = os.path.join(self.tmp.name, "kb")
        os.makedirs(self.kb_dir, exist_ok=True)
        with open(os.path.join(self.kb_dir, "ml.txt"), "w", encoding="utf-8") as f:
            f.write(
                "Overfitting happens when a model memorizes training noise and fails to generalize.\n"
                "Supervised learning trains models on labeled input-output pairs.\n"
                "Gradient descent updates parameters iteratively to minimize loss.\n"
                "Neural networks learn hierarchical representations from data.\n"
            )
        self.cos = CogniCore(db_path=self.db_path, knowledge_dir=self.kb_dir)
        self.cos.llm.embed = lambda _text: None
        self.cos.controller = Controller(embed=None, model_path=None)
        self.cos.knowledge = Knowledge(self.kb_dir, embed=None, cache_path=os.path.join(self.kb_dir, "kb_cache.json"))

    def tearDown(self):
        self.cos.memory.db.close()
        self.tmp.cleanup()

    def test_router_fallback_and_greeting(self):
        self.assertEqual(self.cos.controller.classify("hi").mode, "greeting")
        self.assertEqual(self.cos.controller.classify("give me a roadmap to learn AI").mode, "plan")
        self.assertEqual(self.cos.controller.classify("what is overfitting?").mode, "answer")

    def test_softmax_classifier_training(self):
        X = [[1.0, 0.0], [0.9, 0.1], [0.0, 1.0], [0.1, 0.9]]
        y = ["plan", "plan", "answer", "answer"]
        clf = SoftmaxClassifier(classes=["plan", "answer"]).fit(X, y, epochs=120, lr=1.0)
        lbl1, p1 = clf.predict([0.95, 0.05])
        lbl2, p2 = clf.predict([0.05, 0.95])
        self.assertEqual(lbl1, "plan")
        self.assertEqual(lbl2, "answer")
        self.assertGreater(p1, 0.7)
        self.assertGreater(p2, 0.7)
        self.assertLess(clf.loss_history[-1], clf.loss_history[0])

    def test_learning_and_self_lookup(self):
        self.cos.respond("My name is Ravi. My goal is to build AI tools.")
        ans_name, tr_name = self.cos.respond("What is my name?")
        ans_goal, tr_goal = self.cos.respond("What is my career goal?")
        self.assertIn("Ravi", ans_name)
        self.assertEqual(tr_name["mode"], "memory-lookup")
        self.assertEqual(tr_goal["mode"], "memory-lookup")
        self.assertIn("build AI tools", ans_goal)

    def test_feedback_lesson_compliance_retry(self):
        self.cos.memory.add("lesson", "Topic 'overfitting' -> MUST follow rule: mention exam analogy", importance=0.95)
        calls = []
        seq = ["Overfitting hurts test accuracy.", "FIX: missing exam analogy.", "Overfitting is like memorizing exam answers."]
        def fake_stream(messages, max_tokens=300, temperature=0.4):
            calls.append(messages)
            yield seq.pop(0)
        self.cos.llm.stream = fake_stream
        ans, tr = self.cos.respond("Why does overfitting hurt test accuracy?")
        self.assertIn("exam", ans.lower())
        self.assertTrue(tr.get("lesson_checked"))
        self.assertTrue(tr.get("lesson_retried"))

    def test_memory_blob_dedup_pruning_and_export(self):
        mem = Memory(os.path.join(self.tmp.name, "blob.db"),
                     embed=lambda s: [1.0, 0.0, 0.0] if "python" in s.lower() else [0.0, 1.0, 0.0],
                     max_episodes=3)
        try:
            id1 = mem.add("fact", "I am learning Python basics")
            id2 = mem.add("fact", "I study Python programming")
            self.assertEqual(id1, id2)
            raw_emb = mem.db.execute("SELECT emb FROM memories WHERE id=?", (id1,)).fetchone()[0]
            self.assertIsInstance(raw_emb, bytes)  # binary BLOB storage

            for i in range(5):
                mem.add("episode", f"Q: q{i} | A: a{i}", importance=0.1 * (i + 1))
            self.assertEqual(mem.counts().get("episode"), 3)  # pruned to max_episodes

            exported = mem.export_json()
            mem.clear()
            self.assertEqual(mem.counts(), {})
            imported = mem.import_json(exported)
            self.assertGreaterEqual(imported, 4)

            # Usage tracking & decay of stale unused memories
            recalled = mem.recall("Python", ("fact",), k=1)
            self.assertEqual(len(recalled), 1)
            acc = mem.db.execute("SELECT access_count FROM memories WHERE id=?", (recalled[0][0],)).fetchone()[0]
            self.assertGreaterEqual(acc, 1)
            old_ts = 1000.0
            mem.db.execute("INSERT INTO memories(kind,content,emb,importance,created,access_count,last_accessed) VALUES(?,?,?,?,?,?,?)",
                           ("episode", "Q: stale | A: stale", None, 0.11, old_ts, 0, old_ts))
            mem.db.commit()
            decay_res = mem.decay_unused(stale_days=14)
            self.assertGreaterEqual(decay_res["pruned"], 1)
        finally:
            mem.db.close()

    def test_reflective_consolidation(self):
        self.cos.memory.add("episode", "Q: What is overfitting? | A: Model memorizes noise", importance=0.5)
        self.cos.memory.add("episode", "Q: Python dict? | A: Key-value mapping", importance=0.5)
        self.cos.memory.add("lesson", "Topic 'Python' -> MUST follow rule: include short code snippet", importance=0.95)
        self.cos.llm.stream = lambda msgs, max_tokens=120, temperature=0.4: iter([
            "User prefers concise answers with short Python code examples."
        ])
        created = self.cos.learner.consolidate(self.cos.llm)
        self.assertEqual(len(created), 1)
        self.assertIn("Python", created[0])
        self.assertEqual(len(self.cos.memory.listing("insight")), 1)

    def test_secret_redaction_and_token_budget(self):
        raw = "My api_key=supersecret123 and sk-proj-abcdef1234567890abcd"
        cleaned = redact(raw)
        self.assertNotIn("supersecret123", cleaned)
        self.assertNotIn("sk-proj-abcdef1234567890abcd", cleaned)
        self.cos.memory.add("fact", raw)
        stored = self.cos.memory.listing("fact")[0]
        self.assertIn("[REDACTED:", stored)

        big_notes = ["Very long note " + ("x" * 900) for _ in range(8)]
        msgs, _ = brain.build(
            "Explain ML", "answer", {"name": "Ravi"}, ["fact 1"],
            ["MUST include analogy"], [], big_notes, []
        )
        self.assertLessEqual(len(msgs[0]["content"]), brain.MAX_SYSTEM_CHARS + 120)
        self.assertIn("MUST include analogy", msgs[0]["content"])

    def test_explicit_memory_commands_and_read_tool(self):
        self.cos.respond("Remember that I love robotics and drones.")
        self.assertTrue(any("robotics" in f.lower() for f in self.cos.memory.listing("fact")))
        self.cos.respond("Forget robotics")
        self.assertFalse(any("robotics" in f.lower() for f in self.cos.memory.listing("fact")))

        self.cos.llm.stream = lambda msgs, max_tokens=320, temperature=0.4: iter(["Summary: ML notes."])
        ans, tr = self.cos.respond("/read ml.txt")
        self.assertEqual(tr["mode"], "read")
        self.assertIn("Summary", ans)

    def test_hybrid_knowledge_and_pdf_chunking(self):
        hits = self.cos.knowledge.search("overfitting generalize", mode="bm25")
        self.assertEqual(len(hits), 1)
        self.assertTrue(hits[0].startswith("[ml.txt] "))
        # Mock dense embeddings so hybrid RRF merges dense + bm25
        self.cos.knowledge.embed = lambda s: [1.0, 0.0] if "neural" in s.lower() or "deep" in s.lower() else [0.0, 1.0]
        hybrid_hits = self.cos.knowledge.search("deep representations", k=2, mode="hybrid")
        self.assertTrue(any("Neural networks" in h for h in hybrid_hits))
        chunks = _chunk_pdf_text("First sentence is long enough. Second sentence adds detail about AI systems.", max_chars=45)
        self.assertGreaterEqual(len(chunks), 2)

    def test_web_endpoints_and_export_import(self):
        srv = ThreadingHTTPServer(("127.0.0.1", 0), web.create_app(self.cos))
        port = srv.server_address[1]
        th = threading.Thread(target=srv.serve_forever, daemon=True)
        th.start()
        try:
            opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            base = f"http://127.0.0.1:{port}"
            html = opener.open(base + "/").read().decode("utf-8")
            self.assertIn("CogniCore", html)

            st = json.loads(opener.open(base + "/api/status").read().decode("utf-8"))
            self.assertIn("model", st)
            self.assertEqual(st["knowledge_files"], ["ml.txt"])

            req_prof = urllib.request.Request(
                base + "/api/profile",
                data=json.dumps({"key": "name", "value": "Ravi"}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            prof = json.loads(opener.open(req_prof).read().decode("utf-8"))
            self.assertEqual(prof["state"]["profile"]["name"], "Ravi")

            req_chat = urllib.request.Request(
                base + "/api/chat",
                data=json.dumps({"message": "hi", "deep": False}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            sse = opener.open(req_chat).read().decode("utf-8")
            self.assertIn('"type": "token"', sse)
            self.assertIn('"type": "done"', sse)

            exported = json.loads(opener.open(base + "/api/export").read().decode("utf-8"))
            self.assertEqual(exported["profile"]["name"], "Ravi")
            self.cos.memory.clear()
            req_imp = urllib.request.Request(
                base + "/api/import",
                data=json.dumps(exported).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            imp_res = json.loads(opener.open(req_imp).read().decode("utf-8"))
            self.assertEqual(imp_res["state"]["profile"]["name"], "Ravi")

            # Multi-session chat threads + file upload
            req_sess = urllib.request.Request(base + "/api/sessions", data=b"{}", headers={"Content-Type": "application/json"}, method="POST")
            sid = json.loads(opener.open(req_sess).read().decode("utf-8"))["session_id"]
            req_schat = urllib.request.Request(
                base + "/api/chat",
                data=json.dumps({"message": "hi", "session_id": sid}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            opener.open(req_schat).read()
            hist = json.loads(opener.open(base + f"/api/sessions/{sid}").read().decode("utf-8"))
            self.assertEqual(len(hist["messages"]), 2)

            b64 = base64.b64encode(b"Gradient clipping prevents exploding gradients in deep networks.\n").decode("ascii")
            req_up = urllib.request.Request(
                base + "/api/knowledge/upload",
                data=json.dumps({"filename": "deep_notes.txt", "data_b64": b64}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            up_res = json.loads(opener.open(req_up).read().decode("utf-8"))
            self.assertEqual(up_res["saved"], "deep_notes.txt")
            self.assertIn("deep_notes.txt", up_res["state"]["knowledge_files"])

            req_quiz = urllib.request.Request(
                base + "/api/quiz",
                data=json.dumps({"filename": "deep_notes.txt", "count": 1}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            q_res = json.loads(opener.open(req_quiz).read().decode("utf-8"))
            self.assertGreaterEqual(len(q_res["questions"]), 1)

            req_rec = urllib.request.Request(
                base + "/api/quiz/record",
                data=json.dumps({"filename": "deep_notes.txt", "topic": "Gradient clipping", "correct": False}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            rec_res = json.loads(opener.open(req_rec).read().decode("utf-8"))
            self.assertTrue(rec_res["recorded"])
            self.assertTrue(any("Gradient clipping" in f for f in rec_res["state"]["facts"]))

            req_vis = urllib.request.Request(
                base + "/api/visual",
                data=json.dumps({"question": "How does gradient descent work?", "answer": "1. Initialize weights. 2. Compute loss. 3. Update weights."}).encode("utf-8"),
                headers={"Content-Type": "application/json"},
                method="POST",
            )
            vis_res = json.loads(opener.open(req_vis).read().decode("utf-8"))
            self.assertIn("visual", vis_res)
            self.assertGreaterEqual(len(vis_res["visual"]["nodes"]), 2)
        finally:
            srv.shutdown()
            srv.server_close()


if __name__ == "__main__":
    unittest.main()
