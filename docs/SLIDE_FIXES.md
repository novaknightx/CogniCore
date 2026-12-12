# `B14.pptx` Update Checklist (Ready to Apply)

Once you place `B14.pptx` into `C:\Users\dudea\cognitiveOS` (or upload it in chat), apply these exact updates:

1. **Fix Typos:**
   - Slide 2 (Outline): `Challengaes` → `Challenges`
   - Slide 5: `STATEMANT` → `STATEMENT`

2. **Fix Tools Used Slides:**
   - Replace the slide mixing evaluation metrics with tools, and update Slide 27 (remove LangChain & ChromaDB) to your actual stack:
     - **Language & Runtime:** Python 3.13
     - **Local LLM & Embeddings:** Ollama (`qwen3:1.7b` + `nomic-embed-text`)
     - **Intent Routing:** Trained Multinomial Logistic Regression / Softmax classifier (`cos/classifier.py`, `data/intent_model.json`) with regex fallback
     - **Memory Store:** SQLite (`cos/memory.py`) with binary `BLOB` embeddings, semantic deduplication, episode pruning, and JSON export/import
     - **Knowledge Retrieval:** Hybrid RAG (custom BM25 + Dense `nomic-embed-text` fused via Reciprocal Rank Fusion) over `.txt`, `.md`, and `.pdf` (`pypdf`) with persistent `kb_cache.json`
     - **HTTP & Web UI:** `requests` + Python `ThreadingHTTPServer` (`web.py` + `web/index.html`) with Compare Mode & inline `/why` visual context

3. **Slide 29 — Architecture / Workflow Diagram:**
   - Insert `docs/architecture_workflow.png` (rendered from `docs/architecture_workflow.svg`).

4. **Results Slide (Verified Numbers from JSON outputs):**
   - **Personal Recall (`bench.py`):** CogniCore **4/4** vs. Plain Ollama **0/4**
   - **Quality Score (`eval.py`, 20 questions):** CogniCore **89/100** vs. Plain Ollama **84/100** (+5)
   - **Intent Routing (`router_eval.py`, 24 held-out queries):** Trained Softmax Classifier **23/24 (95.8%, Macro-F1 `0.9581`)** vs. Regex **15/24 (62.5%, Macro-F1 `0.5701`)**
   - **Knowledge Retrieval (`retrieval_eval.py`, 12 queries):** Recall@3 **`0.92` (`11/12`)** across BM25/Dense/Hybrid RRF (Dense MRR **`0.9167`**, BM25/Hybrid MRR **`0.8750`**)
   - **Module Ablation (`ablation.py`, 8 queries):** Plain LLM **`5/8 (62.5%)`** → +Memory/+Hybrid KB/+Feedback/+Reflexion **`7/8 (87.5%)`**
   - **Learning Experiment (`eval.py`):** **1/5 improved**, **0/5 regressed** after negative feedback + lesson injection
