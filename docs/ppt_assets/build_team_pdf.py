import os
import subprocess
import tempfile
import pathlib

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
OUT_DIR = r"C:\Users\dudea\cognitiveOS\docs\ppt_assets"
HTML_PATH = os.path.join(OUT_DIR, "team_script.html")
PDF_PATH = r"C:\Users\dudea\cognitiveOS\CogniCore_Team_Script_B14.pdf"

html = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<style>
  @page { size: A4; margin: 14mm 15mm; }
  * { box-sizing: border-box; font-family: 'Segoe UI', Arial, sans-serif; }
  body { color: #1e293b; font-size: 11.5px; line-height: 1.46; margin: 0; }
  .cover {
    background: linear-gradient(135deg, #0f172a, #1e3a8a);
    color: #fff; padding: 18px 22px; border-radius: 12px; margin-bottom: 14px;
  }
  .cover h1 { margin: 0 0 6px; font-size: 20px; color: #38bdf8; }
  .cover p { margin: 2px 0; font-size: 11.8px; color: #e2e8f0; }
  .summary-table { width: 100%; border-collapse: collapse; margin-bottom: 14px; font-size: 11px; }
  .summary-table th, .summary-table td { border: 1px solid #cbd5e1; padding: 7px 9px; text-align: left; }
  .summary-table th { background: #0070c0; color: #fff; }
  .summary-table tr:nth-child(even) td { background: #f8fafc; }

  .member {
    border: 1.5px solid #cbd5e1; border-radius: 10px; padding: 13px 15px;
    margin-bottom: 13px; page-break-inside: avoid; background: #ffffff;
  }
  .m1 { border-left: 6px solid #2563eb; }
  .m2 { border-left: 6px solid #059669; }
  .m3 { border-left: 6px solid #7c3aed; }
  .m4 { border-left: 6px solid #ea580c; }
  .m-head { display: flex; justify-content: space-between; align-items: center; border-bottom: 1px solid #e2e8f0; padding-bottom: 6px; margin-bottom: 8px; }
  .m-name { font-size: 14.5px; font-weight: 800; color: #0f172a; }
  .m-slides { background: #0f172a; color: #38bdf8; padding: 3px 10px; border-radius: 999px; font-size: 11px; font-weight: 700; }
  .sec-title { font-weight: 700; color: #0070c0; margin: 7px 0 4px; font-size: 11.5px; text-transform: uppercase; letter-spacing: 0.3px; }
  ul { margin: 4px 0 6px; padding-left: 18px; }
  li { margin-bottom: 4px; }
  .script-box { background: #f8fafc; border: 1px solid #e2e8f0; border-radius: 8px; padding: 8px 11px; margin-top: 6px; font-style: italic; color: #334155; }
  .qa-box { background: #eff6ff; border: 1px solid #bfdbfe; border-radius: 8px; padding: 8px 11px; margin-top: 7px; }
  .demo-box { background: #0f172a; color: #f8fafc; border-radius: 10px; padding: 14px 16px; page-break-inside: avoid; margin-top: 12px; }
  .demo-box h2 { margin: 0 0 8px; font-size: 14.5px; color: #38bdf8; }
  .demo-box li { color: #e2e8f0; }
  code { background: rgba(148,163,199,0.2); padding: 1px 4px; border-radius: 4px; font-family: Consolas, monospace; font-size: 10.5px; }
  .pb { page-break-before: always; }
</style>
</head>
<body>

<div class="cover">
  <h1>CogniCore — Equal Team Presentation &amp; Speaker Distribution Guide</h1>
  <p><b>Project Title:</b> CogniCore: A Cognitive Controller Model for LLMs (50-Slide Final Deck: <code>CogniCore_B14_Final.pptx</code>)</p>
  <p><b>College:</b> Nalla Malla Reddy Engineering College (Autonomous), Dept. of AIML &nbsp;|&nbsp; <b>Batch No.:</b> 14 &nbsp;|&nbsp; <b>Guide:</b> Mrs. D. Lakshman Babu</p>
</div>

<table class="summary-table">
  <tr>
    <th>Speaker</th>
    <th>Roll Number</th>
    <th>Assigned Slides (Equal)</th>
    <th>Main Sections Owned</th>
    <th>Est. Time</th>
  </tr>
  <tr>
    <td><b>1. DUDE ARAVIND</b></td>
    <td>23B61A6680</td>
    <td><b>Slides 1 – 13</b> (13 slides)</td>
    <td>Title, Outline, Abstract, Intro, Motivation, Problem, Objectives, Gap, Existing vs. Proposed System, Techniques, Features, Knowledge</td>
    <td>~3.5 mins</td>
  </tr>
  <tr>
    <td><b>2. KOMMU ARAVIND</b></td>
    <td>23B61A6689</td>
    <td><b>Slides 14 – 26</b> (13 slides)</td>
    <td>Literature Review (16 Papers), Method 1 (Softmax Router), Method 2 (Hybrid RAG), Method 3 (Feedback Learning), System &amp; Brain Flow</td>
    <td>~3.5 mins</td>
  </tr>
  <tr>
    <td><b>3. V VAMSHI KISHORE</b></td>
    <td>23B61A66C1</td>
    <td><b>Slides 27 – 38</b> (12 slides)</td>
    <td>7-Stage Working, 4 Live Web UI Screenshots, Component Deep-Dive, Storage Engineering (BLOBs), Applications, Tech Stack, Innovations</td>
    <td>~3.5 mins</td>
  </tr>
  <tr>
    <td><b>4. Y MEENAKSHI</b></td>
    <td>24b65A6604</td>
    <td><b>Slides 39 – 50</b> (12 slides)</td>
    <td>Advantages/Challenges, Unit Tests (10/10), Key Metrics, Learning Curve, Retrieval Eval, Feedback Eval, Ablation, Recall, Conclusion, Refs</td>
    <td>~3.5 mins</td>
  </tr>
</table>

<div class="member m1">
  <div class="m-head">
    <div class="m-name">Speaker 1: DUDE ARAVIND (23B61A6680)</div>
    <div class="m-slides">Slides 1 – 13 (13 Slides)</div>
  </div>
  <div class="sec-title">What You Need to Explain (Slide by Slide)</div>
  <ul>
    <li><b>Slides 1–3 (Title, Outline &amp; Abstract):</b> Greet the panel &amp; guide Mrs. D. Lakshman Babu. Introduce CogniCore: a <b>100% local</b> cognitive controller on Ollama (<code>qwen3:1.7b</code> + <code>nomic-embed-text</code>) with SQLite memory, Hybrid RAG, feedback learning, and <code>/why</code>.</li>
    <li><b>Slides 4–7 (Intro, Motivation, Problem &amp; Objectives):</b> Contrast cloud chatbots (forget after every session, internet-needed) vs. CogniCore. State the 4 problems: stateless generation, brittle regex routing (62.5%), single-mode retrieval, and no feedback learning.</li>
    <li><b>Slides 8–10 (Research Gap, Existing Design &amp; Proposed 5-Layer System):</b> Show plain Ollama scores <b>0/4</b> recall vs. CogniCore <b>4/4</b>, and walk through the 5 layers of the Proposed Architecture diagram.</li>
    <li><b>Slides 11–13 (Techniques, Feature Extraction &amp; Knowledge Sources):</b> Explain 0-LLM profile extraction (name/goal/style), 768-d vectors, and <code>.txt</code>/<code>.md</code>/<code>.pdf</code> ingestion via <code>pypdf</code> cached in <code>kb_cache.json</code>.</li>
  </ul>
  <div class="script-box"><b>Opening Line:</b> "Good morning everyone. I am Dude Aravind from Batch 14. Our project CogniCore transforms a stateless local LLM into a personal, self-improving cognitive assistant running 100% offline."</div>
  <div class="qa-box"><b>Likely Viva Q&amp;A:</b> <i>"Why not just use ChatGPT or plain Ollama?"</i> → "ChatGPT sends private data to the cloud; plain Ollama runs locally but forgets everything across sessions (0/4 recall) and cannot learn from user corrections."</div>
</div>

<div class="member m2">
  <div class="m-head">
    <div class="m-name">Speaker 2: KOMMU ARAVIND (23B61A6689)</div>
    <div class="m-slides">Slides 14 – 26 (13 Slides)</div>
  </div>
  <div class="sec-title">What You Need to Explain (Slide by Slide)</div>
  <ul>
    <li><b>Slides 14–18 (Literature Review — 16 Papers):</b> Summarize by grouping into 3 themes instead of reading every row: <b>RAG &amp; Verification</b> (Papers 1–6, 8–9), <b>Brain-Inspired &amp; Self-Reflection</b> (Papers 7, 10–14), and <b>Memory Scheduling &amp; Planning</b> (Papers 15–16).</li>
    <li><b>Slides 19–20 (Method 1 — Softmax Intent Routing):</b> Explain 768-d <code>nomic-embed-text</code> embeddings + pure-Python Multinomial Logistic Regression (68 train samples) routing into 4 intents (<b>95.8% accuracy</b>, <b>0.0s fast path</b> for greetings).</li>
    <li><b>Slides 21–22 (Method 2 — Hybrid RAG):</b> Explain why combining <b>Sparse BM25</b> (exact keywords/formulas like <code>F = ma</code>) + <b>Dense Cosine</b> (paraphrases) via <b>RRF</b> (<code>1/(60+rank)</code>) reaches <b>0.917 Recall@3</b>.</li>
    <li><b>Slides 23–26 (Method 3 — Feedback Learning &amp; Brain Workflow):</b> Explain 0.95-priority Mandatory Rules + PASS/FIX compliance gate (<b>15% → 80%</b>), Insight consolidation every 6 episodes, and the Hippocampus/Neocortex Brain Flow diagrams.</li>
  </ul>
  <div class="script-box"><b>Transition Line:</b> "Thank you Aravind. I will cover our 16-paper Literature Review, the three core ML methods inside CogniCore, and our brain-inspired system workflow."</div>
  <div class="qa-box"><b>Likely Viva Q&amp;A:</b> <i>"Does CogniCore retrain the LLM weights on feedback?"</i> → "No—retraining on a laptop is slow. Instead, CogniCore stores strict 0.95-priority Feedback Rules and enforces them with a PASS/FIX check before answering."</div>
</div>

<div class="pb"></div>

<div class="member m3">
  <div class="m-head">
    <div class="m-name">Speaker 3: V VAMSHI KISHORE (23B61A66C1)</div>
    <div class="m-slides">Slides 27 – 38 (12 Slides)</div>
  </div>
  <div class="sec-title">What You Need to Explain (Slide by Slide)</div>
  <ul>
    <li><b>Slides 27–28 (How CogniCore Works — Stages 1 to 7):</b> Walk step-by-step from Passive Learner &amp; Secret Redactor → Softmax Router → Fast Path / Parallel Retrieval → 3,600-char Brain Synthesis → Reflexion / Compliance → SSE <code>/why</code> Output → Feedback &amp; Consolidation.</li>
    <li><b>Slides 29–32 (Live Web UI Screenshots):</b> Present the 4 real screenshots: Chat + <code>/why</code> Reasoning Trace, 4-column animated <b>Brain Flow</b>, <b>Notes &amp; Bench</b> live metrics + PDF uploader, and <b>Memory</b> profile/insights/JSON export.</li>
    <li><b>Slides 33–35 (Component Deep-Dive &amp; Storage Engineering):</b> Explain the clean Python modules (<code>cos/classifier.py</code>, <code>controller.py</code>, <code>memory.py</code>, <code>redact.py</code>, <code>knowledge.py</code>, <code>brain.py</code>, <code>engine.py</code>) and how binary <code>float32</code> BLOBs shrink vector storage ~4x inside SQLite with deduplication &amp; decay.</li>
    <li><b>Slides 36–38 (Applications, Real Tech Stack &amp; Innovations):</b> Emphasize <b>zero LangChain or ChromaDB</b>—100% custom Python 3.13 + Ollama + SQLite, plus 0.0s fast path, <code>/why</code> badges, and Compare Mode.</li>
  </ul>
  <div class="script-box"><b>Transition Line:</b> "Thank you. Now I will walk through how CogniCore processes each request end-to-end, our live Web UI, our custom Python &amp; SQLite storage engineering, and our real technology stack."</div>
  <div class="qa-box"><b>Likely Viva Q&amp;A:</b> <i>"Why store vectors as binary BLOBs in SQLite instead of ChromaDB?"</i> → "Binary float32 BLOBs avoid external vector DB overhead, cut storage size ~4x vs JSON, and keep the entire assistant in one portable SQLite file."</div>
</div>

<div class="member m4">
  <div class="m-head">
    <div class="m-name">Speaker 4: Y MEENAKSHI (24b65A6604)</div>
    <div class="m-slides">Slides 39 – 50 (12 Slides)</div>
  </div>
  <div class="sec-title">What You Need to Explain (Slide by Slide)</div>
  <ul>
    <li><b>Slide 39 (Advantages, Disadvantages &amp; Challenges):</b> Cover offline privacy, fitting 1.7B LLM + embeddings in 4GB RTX 3050 VRAM, and selective Reflexion gating.</li>
    <li><b>Slides 40–41 (Unit Tests &amp; Key Metrics Dashboard):</b> Highlight <b>10/10 passing unit tests</b> (<code>48.810s</code>) and the 6 headline experimental results.</li>
    <li><b>Slides 42–46 (Learning Curve &amp; All 5 Benchmarks):</b>
      <ul>
        <li><b>Slide 42:</b> Softmax loss dropped <code>1.3863 → 0.3755</code> (10 epochs); Confusion Matrix = <b>23/24 (95.8%)</b>, Macro-F1 <b>0.9581</b>.</li>
        <li><b>Slide 43:</b> Hybrid RAG achieved <b>11/12 (91.7%) Recall@3</b> and <b>0.9167 Dense MRR</b>.</li>
        <li><b>Slide 44:</b> Feedback evaluation jumped from <b>15.0% (3/20) → 80.0% (16/20)</b> (<b>88.2%</b> fix rate, 13 auto-retries).</li>
        <li><b>Slides 45–46:</b> Ablation proved Semantic Memory drove the <b>+25%</b> jump (<code>62.5% → 87.5%</code>), and CogniCore beat Plain Ollama <b>4/4 vs 0/4</b> on recall and <b>89 vs 84</b> on quality.</li>
      </ul>
    </li>
    <li><b>Slides 47–50 (Discussion, Conclusion, Future Scope &amp; References):</b> Discuss the latency trade-off (<code>4.43s → 11.98s</code>), future scope (100+ held-out queries, multimodal), and invite questions.</li>
  </ul>
  <div class="script-box"><b>Closing Line:</b> "In conclusion, CogniCore proves a local 1.7B model with structured memory, hybrid RAG, and feedback rules outperforms stateless baselines privately on a student laptop. Thank you—we are ready for our live demo!"</div>
  <div class="qa-box"><b>Likely Viva Q&amp;A:</b> <i>"Which module gave the biggest accuracy improvement?"</i> → "In our 8-question ablation study, Semantic Memory alone boosted accuracy by +25% (from 62.5% to 87.5%)."</div>
</div>

<div class="demo-box">
  <h2>Equal 4-Member Live Demo Plan (3 Minutes Total)</h2>
  <ul>
    <li><b>Dude Aravind:</b> Double-clicks <code>start_demo.bat</code>, runs <b>Compare Mode</b> (<code>What is my career goal?</code>) → shows <b>0.0s</b> recall vs. Plain Ollama failing.</li>
    <li><b>Kommu Aravind:</b> Asks a knowledge query (<code>What is overfitting in machine learning?</code>) → clicks the <code>[ai.txt]</code> citation badge and explains <b>/why</b>.</li>
    <li><b>V Vamshi Kishore:</b> Opens the <b>Brain Flow</b> tab and replays the 4-column animated cognitive pipeline.</li>
    <li><b>Y Meenakshi:</b> Opens <b>Notes &amp; Bench</b> (showing live metrics &amp; PDF upload) and mentions <code>10/10</code> passing unit tests.</li>
  </ul>
</div>

</body>
</html>
"""

os.makedirs(OUT_DIR, exist_ok=True)
with open(HTML_PATH, "w", encoding="utf-8") as f:
    f.write(html)

with tempfile.TemporaryDirectory() as udir:
    subprocess.run(
        [
            EDGE,
            "--headless=new",
            "--disable-gpu",
            f"--user-data-dir={udir}",
            f"--print-to-pdf={PDF_PATH}",
            "--no-pdf-header-footer",
            pathlib.Path(HTML_PATH).as_uri(),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

print(f"Updated PDF: {PDF_PATH} ({os.path.getsize(PDF_PATH)} bytes)")
