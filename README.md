# CogniCore — A Cognitive Controller Model for LLMs

**CogniCore** is a **100% local, privacy-preserving personal cognitive AI assistant** built in pure Python + SQLite on top of **Ollama** (`qwen3:1.7b` + `nomic-embed-text`) — **zero LangChain, zero ChromaDB, zero cloud APIs**.

It transforms a stateless local LLM into an assistant that routes intents semantically, remembers personal facts and goals across sessions, retrieves grounded answers from your local `.txt`, `.md`, and `.pdf` notes, learns strict rules from user feedback without retraining, and explains every answer transparently via `/why`.

![CogniCore Cognitive Brain Workflow](docs/cognitive_brain_workflow.png)

---

## Key Features

- **Trained Softmax ML Intent Router (`cos/classifier.py`, `cos/controller.py`):** Pure-Python Multinomial Logistic Regression over 768-d `nomic-embed-text` embeddings (`greeting`, `chat`, `answer`, `plan`), with a **0.0s fast path** for greetings & personal memory lookups and regex fallback.
- **Hippocampus Memory (`cos/memory.py` + `cos/redact.py`):** SQLite storage using compact binary `float32` `BLOB` vectors (`struct.pack`), semantic deduplication, usage reinforcement (`access_count`), decay of unused items, episode pruning, and **zero-LLM secret redaction** (masks API keys/passwords before saving).
- **Neocortex Hybrid RAG (`cos/knowledge.py`):** Combines **Sparse BM25** (exact keywords/formulas) + **Dense Cosine** (`nomic-embed-text`) fused via **Reciprocal Rank Fusion (RRF)** over `.txt`, `.md`, and `.pdf` (`pypdf`) files with `[filename]` citations.
- **Feedback-Rule Learning & Reflexion (`cos/learning.py`, `cos/engine.py`):** Converts negative feedback into high-priority (`0.95`) **Mandatory Feedback Rules** enforced by a `PASS`/`FIX` compliance gate (auto-retry), plus `/deep` Reflexion self-review and periodic Generative-Agents **Insight consolidation** every 6 episodes.
- **Interactive Local Web UI (`web.py`, `web/index.html`):**
  - Real-time SSE token & 6-stage pipeline streaming
  - **Compare Mode** (CogniCore vs. Plain Ollama side-by-side)
  - **`/why` Explainability Inspector** & clickable `[filename]` citation badges
  - **4-column animated Brain Flow** visualizer
  - **Interactive Memory & Knowledge Graph** (`Graph` tab)
  - **Live Voice Mode** (`🎤` Mic input + `Voice` read-aloud toggle)
  - **Live Benchmark Charts** & **PDF/Note-to-Quiz Study Coach** (`Notes & Bench` tab)

| Interactive Memory Graph | Live Benchmarks & Study Coach |
| :---: | :---: |
| ![Memory Graph](docs/ppt_assets/verify_graph.png) | ![Notes and Benchmarks](docs/ppt_assets/verify_notes.png) |

---

## Verified Benchmark Results (Local Ollama + `qwen3:1.7b`)

| Benchmark | Baseline | CogniCore | Details |
| :--- | :---: | :---: | :--- |
| **Intent Router (24 Qs)** | 15/24 (62.5%) Regex | **23/24 (95.8%)** | Macro-F1 **0.9581**; loss `1.3863 → 0.3755` |
| **Feedback Learning (20 Qs)** | 3/20 (15.0%) before | **16/20 (80.0%)** | **15/17 (88.2%)** missed cases fixed (13 auto-retries) |
| **Hybrid RAG Retrieval (12 Qs)** | — | **11/12 (91.7%) R@3** | Dense MRR **0.9167**, BM25/Hybrid MRR **0.8750** |
| **Ablation Study (8 Qs)** | 5/8 (62.5%, 4.43s) | **7/8 (87.5%)** | `+25%` gain from Semantic Memory (`7.84s` avg) |
| **Cross-Session Recall (4 Qs)** | 0/4 (0%) Plain Ollama | **4/4 (100%)** | Instant 0.0s self-lookup |
| **Quality Score (20 Qs)** | 84 / 100 | **89 / 100** | Grounded & personalized evaluation |
| **Automated Unit Tests** | — | **10 / 10 PASSED** | `python -m unittest discover -s tests -v` |

---

## Quick Start (Clone & Run Locally)

### 1. Prerequisites
- **Python 3.11+**
- **[Ollama](https://ollama.com/download)** installed and running

### 2. Pull the Local Models
```bash
ollama pull qwen3:1.7b
ollama pull nomic-embed-text
```

### 3. Clone & Install Dependencies
```bash
git clone https://github.com/novaknightx/CogniCore.git
cd CogniCore
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS / Linux:
# source venv/bin/activate
pip install -r requirements.txt
```

### 4. Launch the Web UI
- **Windows (one click):** double-click `start_demo.bat`
- **Or via terminal:**
```bash
python web.py --port 8080
```
Open **http://127.0.0.1:8080** in your browser.

### 5. Optional: Run CLI or Automated Tests
```bash
python main.py                                  # Interactive CLI
python -m unittest discover -s tests -v         # 10/10 automated tests
python router_eval.py                           # Intent router benchmark
python retrieval_eval.py                        # Hybrid RAG benchmark
python ablation.py                              # Ablation study
```

---

## Project Structure

```text
CogniCore/
├── cos/
│   ├── classifier.py       # Pure-Python Softmax ML Intent Router
│   ├── controller.py       # Routing + 0.0s fast-path + regex fallback
│   ├── memory.py           # SQLite float32 BLOB store, dedup, decay, pruning
│   ├── redact.py           # Zero-LLM secret/API-key redaction
│   ├── knowledge.py        # Hybrid RAG (BM25 + Dense RRF) over .txt/.md/.pdf
│   ├── brain.py            # Token-budgeted prompt builder (3,600 chars)
│   ├── learning.py         # Passive learner, Feedback Rules & consolidation
│   ├── llm.py              # Thin Ollama streaming + embedding client
│   └── engine.py           # CogniCore orchestrator, Reflexion & Quiz generator
├── web/
│   └── index.html          # Local SPA (SSE, Graph, Voice, Brain Flow, Quiz)
├── data/                   # Sample notes (ai.txt, physics.txt, python.txt)
├── docs/                   # Diagrams, Demo/Viva guide & PPTX build assets
├── tests/
│   └── test_cognitiveos.py # 10 end-to-end automated unit tests
├── web.py                  # ThreadingHTTPServer backend (zero web framework)
├── main.py                 # Interactive CLI interface
├── start_demo.bat          # One-click Windows launcher
├── requirements.txt        # requests, pypdf
├── CogniCore_B14_Final.pptx       # 50-slide final project presentation
└── CogniCore_Team_Script_B14.pdf  # Equal 4-member team speaker script
```

---

## Team — Batch No. 14 (B.Tech Major Project)
**Nalla Malla Reddy Engineering College (Autonomous), Dept. of AIML**  
**Guide / Supervisor:** Mrs. D. Lakshman Babu

- **DUDE ARAVIND** — `23B61A6680`
- **KOMMU ARAVIND** — `23B61A6689`
- **V VAMSHI KISHORE** — `23B61A66C1`
- **Y MEENAKSHI** — `24b65A6604`
