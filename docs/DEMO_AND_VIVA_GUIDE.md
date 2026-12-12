# CogniCore — Live Demo & Viva Guide (Batch No. 14)

## 1. Starting the Live Demo (One Click)
Double-click `start_demo.bat` in `C:\Users\dudea\cognitiveOS\`, or run in PowerShell:
```powershell
cd C:\Users\dudea\cognitiveOS
.\start_demo.bat
```
It automatically verifies Ollama (`qwen3:1.7b` & `nomic-embed-text`), starts `web.py`, and opens `http://127.0.0.1:8080`.

---

## 2. 3-Minute Live Demo Flow (Show This to Examiners)

1. **Personal Memory + Compare Mode (vs. Plain Ollama)**
   - Click **Teach Profile** (or type: `My name is Aravind. I am a final-year AIML student. My goal is to build local AI systems.`).
   - Toggle **Compare** ON, then ask: `What is my career goal?`
   - **Point out:** CogniCore answers from SQLite in **0.0s** (`4/4` recall), while Plain Ollama says it doesn't know (`0/4` recall).

2. **Hybrid RAG + `/why` Explainability**
   - Ask: `What is overfitting in machine learning?`
   - **Point out:** Inline `/why` badges showing the Softmax Router decision, retrieved `[ai.txt]` citation badge, and the **Last Reasoning Trace** in the right-hand `/why` tab.

3. **Live Feedback-Rule Learning (No Retraining)**
   - Click **Needs work** on an answer and enter a rule (e.g., `Always include a short Python code example`).
   - Ask a follow-up on the same topic — **Point out:** CogniCore injects the `0.95`-priority Mandatory Rule and enforces it via the `PASS/FIX` compliance gate.

4. **Brain Flow Visualizer & Benchmark Panel**
   - Click **Brain Flow** (or **Brain Flow ↗** top-right) to show the 4-column animated cognitive pipeline.
   - Click **Notes & Bench** to show live verified benchmark numbers (`95.8%` Intent Router, `0.9167` Recall@3, `89/100` vs `84/100` Quality) and `.pdf`/`.md`/`.txt` document ingestion.

---

## 3. Live Verification Commands (If Examiners Ask)
```powershell
cd C:\Users\dudea\cognitiveOS
.\venv\Scripts\python.exe -m unittest discover -s tests -v
```
Expected result: **10 / 10 tests pass (`OK`)**.

---

## 4. Top Viva Questions & Quick Answers

- **Q1: How is CogniCore different from ChatGPT or plain Ollama?**
  Runs 100% offline on local Ollama (`qwen3:1.7b` + `nomic-embed-text`), remembers personal facts/goals across sessions (`4/4` vs `0/4`), learns strict rules from user feedback (`15.0% -> 80.0%`), and explains every answer via `/why`.
- **Q2: Do you use LangChain or ChromaDB?**
  No. Everything is built from scratch in Python 3.13 + SQLite: custom `SoftmaxClassifier`, custom `BM25 + Dense RRF`, and compact binary `float32` BLOBs inside `data/cognitiveos.db`.
- **Q3: How does the Intent Router work and how accurate is it?**
  `cos/classifier.py` trains a Multinomial Logistic Regression (Softmax) classifier over `768-d` `nomic-embed-text` vectors (`68` training examples). It achieves **95.8% accuracy (`23/24`, Macro-F1 `0.9581`)** vs. **62.5%** for regex rules.
- **Q4: How does Hybrid RAG work?**
  `cos/knowledge.py` runs Sparse `BM25` (exact keywords/formulas) + Dense `nomic-embed-text` cosine similarity, fused via **Reciprocal Rank Fusion** (`1/(60+rank)`), achieving **91.7% (`11/12`) Recall@3** and **0.9167 Dense MRR**.
- **Q5: What did the Ablation Study show?**
  On the 8-query ablation: Plain LLM `62.5% (4.43s)` → `+Semantic Memory` jumped to `87.5% (7.84s)` → `+Hybrid KB` `87.5% (10.00s)` → `+Feedback` `87.5% (10.48s)` → `+Reflexion /deep` `87.5% (11.98s)`. So Semantic Memory drives the `+25%` accuracy gain, and `/deep` is gated selectively to keep normal chats fast.
