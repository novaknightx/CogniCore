import os
import subprocess
import tempfile

EDGE = r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
OUT_DIR = r"C:\Users\dudea\cognitiveOS\docs\ppt_assets"
os.makedirs(OUT_DIR, exist_ok=True)


def render_html(name: str, html: str, width: int, height: int):
    html_path = os.path.join(OUT_DIR, f"{name}.html")
    png_path = os.path.join(OUT_DIR, f"{name}.png")
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(html)
    with tempfile.TemporaryDirectory() as udir:
        cmd = [
            EDGE,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            f"--user-data-dir={udir}",
            f"--window-size={width},{height}",
            f"--screenshot={png_path}",
            f"file:///{html_path.replace(os.sep, '/')}",
        ]
        subprocess.run(cmd, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    print(f"Rendered {png_path} ({os.path.getsize(png_path)} bytes)")


BASE_CSS = """
* { box-sizing: border-box; margin: 0; padding: 0; font-family: 'Segoe UI', Arial, sans-serif; }
body { background: #ffffff; color: #1e293b; overflow: hidden; }
"""

# 1. Proposed Layered Architecture
proposed_html = f"""<!DOCTYPE html><html><head><style>{BASE_CSS}
body {{ width: 1280px; height: 680px; padding: 24px 36px; background: #f8fafc; }}
.wrap {{ display: flex; flex-direction: column; gap: 14px; height: 100%; justify-content: center; }}
.layer {{ border-radius: 12px; padding: 14px 20px; border: 2px solid; display: flex; align-items: center; gap: 18px; box-shadow: 0 2px 8px rgba(15,23,42,0.06); }}
.l-tag {{ width: 210px; flex-shrink: 0; font-weight: 700; font-size: 16px; }}
.l-sub {{ font-size: 12px; opacity: 0.85; font-weight: 500; margin-top: 2px; }}
.boxes {{ display: flex; gap: 12px; flex: 1; }}
.box {{ flex: 1; background: #ffffff; border-radius: 8px; padding: 10px 12px; border: 1px solid rgba(15,23,42,0.12); }}
.box h4 {{ font-size: 14px; margin-bottom: 3px; color: #0f172a; }}
.box p {{ font-size: 12px; color: #475569; line-height: 1.35; }}
.arrow {{ text-align: center; font-size: 18px; color: #3b82f6; font-weight: 700; line-height: 1; }}
.l1 {{ background: #eff6ff; border-color: #3b82f6; color: #1d4ed8; }}
.l2 {{ background: #f5f3ff; border-color: #8b5cf6; color: #6d28d9; }}
.l3 {{ background: #ecfdf5; border-color: #10b981; color: #047857; }}
.l4 {{ background: #fff7ed; border-color: #f97316; color: #c2410c; }}
.l5 {{ background: #f1f5f9; border-color: #64748b; color: #334155; }}
</style></head><body>
<div class="wrap">
  <div class="layer l1">
    <div class="l-tag">1. Interaction &amp; UI Layer<div class="l-sub">web.py + main.py</div></div>
    <div class="boxes">
      <div class="box"><h4>Local Web UI (SSE)</h4><p>ThreadingHTTPServer, token &amp; stage streaming, multi-session chats</p></div>
      <div class="box"><h4>Interactive CLI &amp; /why</h4><p>Slash commands (/deep, /why, /read, /consolidate) &amp; Compare Mode</p></div>
      <div class="box"><h4>Brain Flow Visualizer</h4><p>Live 4-column animated cognitive pipeline + feedback drawer</p></div>
    </div>
  </div>
  <div class="arrow">▼</div>
  <div class="layer l2">
    <div class="l-tag">2. Control &amp; Passive Learning<div class="l-sub">controller.py + learning.py</div></div>
    <div class="boxes">
      <div class="box"><h4>Softmax ML Intent Router</h4><p>768-d nomic-embed-text + Multinomial Logistic Regression (95.8% acc)</p></div>
      <div class="box"><h4>0.0s Fast-Path Gate</h4><p>Instant responses for greetings &amp; personal memory lookups (0 LLM calls)</p></div>
      <div class="box"><h4>Passive Learner &amp; Redactor</h4><p>Regex fact/goal/style extraction + secret masking before persistence</p></div>
    </div>
  </div>
  <div class="arrow">▼</div>
  <div class="layer l3">
    <div class="l-tag">3. Memory &amp; Knowledge Layer<div class="l-sub">memory.py + knowledge.py</div></div>
    <div class="boxes">
      <div class="box"><h4>Hippocampus (SQLite BLOBs)</h4><p>Facts, Insights, Feedback Rules, Episodes; cosine × importance × recency</p></div>
      <div class="box"><h4>Neocortex (Hybrid RAG)</h4><p>Sparse BM25 + Dense embeddings fused via Reciprocal Rank Fusion (RRF)</p></div>
      <div class="box"><h4>Document Ingestion</h4><p>.txt, .md, .pdf (pypdf) chunking with [filename] source citations</p></div>
    </div>
  </div>
  <div class="arrow">▼</div>
  <div class="layer l4">
    <div class="l-tag">4. Synthesis &amp; Metacognition<div class="l-sub">brain.py + engine.py</div></div>
    <div class="boxes">
      <div class="box"><h4>Token-Budgeted Brain</h4><p>3,600-char system prompt prioritizing Mandatory Feedback Rules &amp; profile</p></div>
      <div class="box"><h4>Reflexion &amp; Compliance Check</h4><p>PASS/FIX rule verification + auto-retry; /deep draft-review-rewrite</p></div>
      <div class="box"><h4>Offline Local LLM (Ollama)</h4><p>qwen3:1.7b synthesis + nomic-embed-text embeddings (100% private)</p></div>
    </div>
  </div>
  <div class="arrow">▼</div>
  <div class="layer l5">
    <div class="l-tag">5. Consolidation &amp; Storage<div class="l-sub">data/cognitiveos.db + json</div></div>
    <div class="boxes">
      <div class="box"><h4>Episode-to-Insight Synthesis</h4><p>Every 6 episodes qwen3:1.7b distills durable behavioral insights</p></div>
      <div class="box"><h4>Memory Hygiene</h4><p>Usage reinforcement, decay of unused items, deduplication &amp; pruning</p></div>
      <div class="box"><h4>Portable Persistence</h4><p>Binary float32 BLOBs, kb_cache.json, JSON export/import backup</p></div>
    </div>
  </div>
</div>
</body></html>"""

# 2. Method 1: Semantic Intent Routing
method1_html = f"""<!DOCTYPE html><html><head><style>{BASE_CSS}
body {{ width: 1200px; height: 640px; padding: 28px; background: #f8fafc; display: flex; flex-direction: column; justify-content: center; gap: 22px; }}
.row {{ display: flex; align-items: center; justify-content: center; gap: 16px; }}
.card {{ background: #fff; border: 2px solid #3b82f6; border-radius: 12px; padding: 16px 18px; width: 230px; text-align: center; box-shadow: 0 3px 10px rgba(30,64,175,0.08); }}
.card.purple {{ border-color: #7c3aed; }}
.card.green {{ border-color: #10b981; background: #ecfdf5; }}
.card.amber {{ border-color: #f59e0b; background: #fffbeb; }}
.card h3 {{ font-size: 16px; color: #0f172a; margin-bottom: 6px; }}
.card p {{ font-size: 13px; color: #475569; line-height: 1.4; }}
.arr {{ font-size: 26px; color: #2563eb; font-weight: 800; }}
.branches {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 14px; margin-top: 8px; }}
.b {{ background: #fff; border-radius: 10px; padding: 14px; border-top: 5px solid #2563eb; box-shadow: 0 2px 8px rgba(0,0,0,0.06); }}
.b.g {{ border-top-color: #10b981; }}
.b.c {{ border-top-color: #06b6d4; }}
.b.p {{ border-top-color: #8b5cf6; }}
.b.o {{ border-top-color: #f97316; }}
.b h4 {{ font-size: 15px; margin-bottom: 6px; }}
.b p {{ font-size: 12.5px; color: #475569; line-height: 1.4; }}
.metrics {{ display: flex; justify-content: center; gap: 24px; margin-top: 6px; }}
.pill {{ background: #1e293b; color: #fff; padding: 10px 20px; border-radius: 999px; font-size: 14px; font-weight: 600; }}
.pill span {{ color: #38bdf8; }}
</style></head><body>
  <div class="row">
    <div class="card"><h3>1. User Query</h3><p>Raw natural language input from Web UI or CLI</p></div>
    <div class="arr">→</div>
    <div class="card purple"><h3>2. nomic-embed-text</h3><p>768-d dense vector embedding, L2-normalized</p></div>
    <div class="arr">→</div>
    <div class="card"><h3>3. Softmax Classifier</h3><p>Pure-Python Multinomial Logistic Regression (68 train samples)</p></div>
    <div class="arr">→</div>
    <div class="card amber"><h3>4. Regex Fallback</h3><p>Triggered only if Ollama embedding service is unavailable</p></div>
  </div>
  <div class="branches">
    <div class="b g"><h4>greeting (F1: 0.91)</h4><p><b>0.0s Fast Path</b><br>0 LLM calls. Personalized greeting using stored SQLite user name.</p></div>
    <div class="b c"><h4>chat (F1: 0.92)</h4><p><b>Memory + Profile</b><br>Retrieves personal facts, insights &amp; episodes for conversational reply.</p></div>
    <div class="b p"><h4>answer (F1: 1.00)</h4><p><b>Memory + Hybrid RAG</b><br>Retrieves [file] knowledge chunks + feedback rules for factual Q&amp;A.</p></div>
    <div class="b o"><h4>plan (F1: 1.00)</h4><p><b>Full Cognitive Pipeline</b><br>Memory + Knowledge + structured step-by-step planning + Reflexion.</p></div>
  </div>
  <div class="metrics">
    <div class="pill">Regex Baseline: <span>15/24 (62.5%)</span> | Macro-F1: <span>0.5701</span></div>
    <div class="pill">Softmax ML Router: <span>23/24 (95.8%)</span> | Macro-F1: <span>0.9581</span></div>
    <div class="pill">Training Loss: <span>1.3863 → 0.3755</span></div>
  </div>
</body></html>"""

# 3. Method 2: Hybrid RAG
method2_html = f"""<!DOCTYPE html><html><head><style>{BASE_CSS}
body {{ width: 1200px; height: 640px; padding: 28px; background: #f8fafc; display: flex; flex-direction: column; justify-content: center; gap: 20px; }}
.grid {{ display: grid; grid-template-columns: 220px 40px 330px 40px 260px 40px 210px; align-items: center; }}
.box {{ background: #fff; border: 2px solid #0284c7; border-radius: 12px; padding: 16px; box-shadow: 0 3px 10px rgba(2,132,199,0.08); }}
.box h3 {{ font-size: 15px; color: #0f172a; margin-bottom: 6px; }}
.box p {{ font-size: 12.5px; color: #475569; line-height: 1.4; }}
.dual {{ display: flex; flex-direction: column; gap: 14px; }}
.box.sparse {{ border-color: #0d9488; background: #f0fdfa; }}
.box.dense {{ border-color: #7c3aed; background: #f5f3ff; }}
.box.rrf {{ border-color: #ea580c; background: #fff7ed; }}
.box.cite {{ border-color: #16a34a; background: #f0fdf4; }}
.arr {{ text-align: center; font-size: 26px; font-weight: 800; color: #0284c7; }}
.metrics {{ display: flex; justify-content: center; gap: 20px; }}
.pill {{ background: #0f172a; color: #fff; padding: 10px 18px; border-radius: 10px; font-size: 13.5px; font-weight: 600; }}
.pill span {{ color: #34d399; }}
</style></head><body>
  <div class="grid">
    <div class="box"><h3>Document Corpus</h3><p>Local files in <code>data/</code>:<br>• .txt &amp; .md files<br>• .pdf via <code>pypdf</code><br>• Persistent <code>kb_cache.json</code></p></div>
    <div class="arr">→</div>
    <div class="dual">
      <div class="box sparse"><h3>Sparse Path: Custom BM25</h3><p>Exact keyword &amp; formula matching (TF-IDF saturation k1=1.5, length norm b=0.75). Recall@3: <b>0.92</b>, MRR: <b>0.875</b></p></div>
      <div class="box dense"><h3>Dense Path: nomic-embed-text</h3><p>768-d cosine similarity for paraphrased &amp; conceptual queries. Recall@3: <b>0.92</b>, MRR: <b>0.917</b></p></div>
    </div>
    <div class="arr">→</div>
    <div class="box rrf"><h3>Reciprocal Rank Fusion</h3><p>Score = Σ 1 / (60 + rank<sub>i</sub>)<br>Fuses lexical precision + semantic recall without score scaling.</p></div>
    <div class="arr">→</div>
    <div class="box cite"><h3>Grounded Context</h3><p>Top-k chunks injected with <code>[filename]</code> tags &amp; clickable Web UI badges.</p></div>
  </div>
  <div class="metrics">
    <div class="pill">BM25 Only: <span>11/12 (91.7%) R@3 | 0.875 MRR</span></div>
    <div class="pill">Dense Only: <span>11/12 (91.7%) R@3 | 0.917 MRR</span></div>
    <div class="pill">Hybrid RRF: <span>11/12 (91.7%) R@3 | 0.875 MRR</span></div>
  </div>
</body></html>"""

# 4. Method 3: Feedback-Rule Learning & Consolidation
method3_html = f"""<!DOCTYPE html><html><head><style>{BASE_CSS}
body {{ width: 1200px; height: 640px; padding: 26px; background: #f8fafc; display: flex; flex-direction: column; justify-content: center; gap: 18px; }}
.row {{ display: flex; align-items: stretch; gap: 14px; }}
.step {{ flex: 1; background: #fff; border-radius: 12px; padding: 16px; border: 2px solid #cbd5e1; box-shadow: 0 2px 8px rgba(0,0,0,0.05); }}
.step.s1 {{ border-color: #ef4444; background: #fef2f2; }}
.step.s2 {{ border-color: #3b82f6; background: #eff6ff; }}
.step.s3 {{ border-color: #8b5cf6; background: #f5f3ff; }}
.step.s4 {{ border-color: #10b981; background: #ecfdf5; }}
.num {{ display: inline-block; background: #0f172a; color: #fff; font-size: 12px; font-weight: 700; padding: 3px 10px; border-radius: 999px; margin-bottom: 8px; }}
.step h3 {{ font-size: 15px; margin-bottom: 6px; color: #0f172a; }}
.step p {{ font-size: 12.5px; color: #334155; line-height: 1.45; }}
.arr {{ display: flex; align-items: center; font-size: 24px; font-weight: 800; color: #475569; }}
.bottom {{ display: flex; gap: 16px; }}
.card {{ flex: 1; background: #0f172a; color: #f8fafc; border-radius: 12px; padding: 16px 20px; }}
.card h4 {{ color: #38bdf8; font-size: 15px; margin-bottom: 6px; }}
.card p {{ font-size: 13px; color: #cbd5e1; line-height: 1.45; }}
</style></head><body>
  <div class="row">
    <div class="step s1"><span class="num">STEP 1</span><h3>User Feedback (👍 / 👎)</h3><p>👎 Marks bad episode (importance 0.1) and captures user correction as a <b>Mandatory Feedback Rule</b> (importance 0.95).</p></div>
    <div class="arr">→</div>
    <div class="step s2"><span class="num">STEP 2</span><h3>Rule Retrieval &amp; Injection</h3><p>On future similar queries, semantic search retrieves matching rules and injects them at the top of Brain's 3,600-char prompt.</p></div>
    <div class="arr">→</div>
    <div class="step s3"><span class="num">STEP 3</span><h3>PASS/FIX Compliance Gate</h3><p><code>engine.py</code> checks draft against active rules. If <b>FIX</b>, it auto-rewrites once before streaming the final answer.</p></div>
    <div class="arr">→</div>
    <div class="step s4"><span class="num">STEP 4</span><h3>Verified Improvement</h3><p>20-question eval: Pass rate jumped from <b>3/20 (15.0%)</b> to <b>16/20 (80.0%)</b> — fixing <b>15/17 (88.2%)</b> missed cases.</p></div>
  </div>
  <div class="bottom">
    <div class="card"><h4>Generative-Agents Insight Consolidation (Every 6 Episodes)</h4><p><code>qwen3:1.7b</code> summarizes recurring patterns across recent interactions into durable <b>Insights</b> (importance 0.85), enabling long-term behavioral adaptation without model retraining.</p></div>
    <div class="card"><h4>Reflexion (/deep) &amp; Memory Hygiene</h4><p>Complex queries trigger Draft → Critique → Rewrite. Unused low-importance memories decay over time (<code>decay_unused()</code>) and duplicate facts merge automatically.</p></div>
  </div>
</body></html>"""

# 5. Dark Key Experimental Results Cards
results_cards_html = f"""<!DOCTYPE html><html><head><style>{BASE_CSS}
body {{ width: 1280px; height: 660px; padding: 28px 34px; background: #0f172a; color: #f8fafc; display: flex; flex-direction: column; justify-content: center; gap: 20px; }}
.hdr {{ text-align: center; font-size: 20px; font-weight: 700; color: #38bdf8; letter-spacing: 0.5px; }}
.grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 20px; }}
.card {{ background: #1e293b; border: 1px solid #334155; border-radius: 14px; padding: 22px 20px; border-top: 4px solid #38bdf8; }}
.card.g {{ border-top-color: #10b981; }}
.card.p {{ border-top-color: #a855f7; }}
.card.o {{ border-top-color: #f97316; }}
.card.c {{ border-top-color: #06b6d4; }}
.card.y {{ border-top-color: #eab308; }}
.val {{ font-size: 44px; font-weight: 800; color: #ffffff; margin-bottom: 6px; }}
.lbl {{ font-size: 16px; font-weight: 700; color: #38bdf8; margin-bottom: 6px; }}
.card.g .lbl {{ color: #34d399; }}
.card.p .lbl {{ color: #c084fc; }}
.card.o .lbl {{ color: #fb923c; }}
.card.c .lbl {{ color: #22d3ee; }}
.card.y .lbl {{ color: #facc15; }}
.desc {{ font-size: 13px; color: #cbd5e1; line-height: 1.4; }}
</style></head><body>
  <div class="hdr">COGNICORE — KEY VERIFIED EXPERIMENTAL RESULTS (LOCAL OLLAMA + QWEN3:1.7B)</div>
  <div class="grid">
    <div class="card"><div class="val">95.8%</div><div class="lbl">Softmax Router Accuracy</div><div class="desc">23/24 test queries (Macro-F1: 0.9581) vs. 62.5% (15/24, F1: 0.5701) for Regex baseline.</div></div>
    <div class="card g"><div class="val">80.0%</div><div class="lbl">Post-Feedback Pass Rate</div><div class="desc">Up from 15.0% (3/20 → 16/20) in 20-Q fresh-session eval; 15/17 (88.2%) missed cases fixed.</div></div>
    <div class="card p"><div class="val">0.917</div><div class="lbl">Hybrid RAG Recall@3</div><div class="desc">11/12 queries retrieved exact source chunk in top 3 (Dense MRR: 0.9167, BM25 MRR: 0.8750).</div></div>
    <div class="card o"><div class="val">87.5%</div><div class="lbl">Ablation Accuracy</div><div class="desc">+25.0% gain over Plain LLM (62.5% → 87.5%) when adding Semantic Memory on 8-Q benchmark.</div></div>
    <div class="card c"><div class="val">4 / 4</div><div class="lbl">Personal Memory Recall</div><div class="desc">100% personal fact &amp; goal recall vs. 0/4 (0%) for stateless Plain Ollama baseline.</div></div>
    <div class="card y"><div class="val">0.0s</div><div class="lbl">Fast-Path Response Time</div><div class="desc">Instant greetings &amp; personal memory lookups (0 LLM calls); 10/10 unit tests passing.</div></div>
  </div>
</body></html>"""

# 6. Results Charts
results_charts_html = f"""<!DOCTYPE html><html><head><style>{BASE_CSS}
body {{ width: 1280px; height: 640px; padding: 26px 32px; background: #f8fafc; display: grid; grid-template-columns: 1fr 1fr; gap: 24px; }}
.panel {{ background: #ffffff; border: 1px solid #cbd5e1; border-radius: 14px; padding: 22px; display: flex; flex-direction: column; gap: 16px; box-shadow: 0 2px 10px rgba(15,23,42,0.05); }}
.panel h3 {{ font-size: 17px; color: #0f172a; border-bottom: 2px solid #e2e8f0; padding-bottom: 8px; }}
.bar-group {{ display: flex; flex-direction: column; gap: 10px; }}
.row {{ display: flex; align-items: center; gap: 10px; }}
.lbl {{ width: 155px; font-size: 13px; font-weight: 600; color: #334155; }}
.track {{ flex: 1; background: #e2e8f0; height: 24px; border-radius: 6px; overflow: hidden; }}
.fill {{ height: 100%; display: flex; align-items: center; justify-content: flex-end; padding-right: 8px; color: #fff; font-size: 12px; font-weight: 700; border-radius: 6px; }}
.b-slate {{ background: #64748b; }}
.b-blue {{ background: #2563eb; }}
.b-red {{ background: #ef4444; }}
.b-green {{ background: #10b981; }}
.b-purple {{ background: #7c3aed; }}
.b-amber {{ background: #f59e0b; }}
.sub {{ font-size: 12px; color: #64748b; margin-top: 4px; }}
</style></head><body>
  <div class="panel">
    <h3>1. Router &amp; Feedback Learning Gains (%)</h3>
    <div class="bar-group">
      <div class="row"><div class="lbl">Regex Router (24Q)</div><div class="track"><div class="fill b-slate" style="width:62.5%">62.5%</div></div></div>
      <div class="row"><div class="lbl">Softmax ML Router</div><div class="track"><div class="fill b-blue" style="width:95.8%">95.8%</div></div></div>
    </div>
    <div class="bar-group" style="margin-top:8px;">
      <div class="row"><div class="lbl">Before Feedback (20Q)</div><div class="track"><div class="fill b-red" style="width:15%">15.0%</div></div></div>
      <div class="row"><div class="lbl">After Feedback (20Q)</div><div class="track"><div class="fill b-green" style="width:80%">80.0%</div></div></div>
    </div>
    <div class="bar-group" style="margin-top:8px;">
      <div class="row"><div class="lbl">Plain Ollama Recall</div><div class="track"><div class="fill b-slate" style="width:4%">0%</div></div></div>
      <div class="row"><div class="lbl">CogniCore Recall</div><div class="track"><div class="fill b-purple" style="width:100%">100% (4/4)</div></div></div>
    </div>
    <div class="sub">All evaluations executed locally on Windows 11 with Ollama (qwen3:1.7b + nomic-embed-text).</div>
  </div>
  <div class="panel">
    <h3>2. Progressive Ablation: Accuracy vs. Latency (8-Q)</h3>
    <div class="bar-group">
      <div class="row"><div class="lbl">Plain LLM (4.43s)</div><div class="track"><div class="fill b-slate" style="width:62.5%">62.5% (5/8)</div></div></div>
      <div class="row"><div class="lbl">+ Semantic Mem (7.84s)</div><div class="track"><div class="fill b-blue" style="width:87.5%">87.5% (7/8)</div></div></div>
      <div class="row"><div class="lbl">+ Hybrid KB (10.00s)</div><div class="track"><div class="fill b-blue" style="width:87.5%">87.5% (7/8)</div></div></div>
      <div class="row"><div class="lbl">+ Feedback (10.48s)</div><div class="track"><div class="fill b-green" style="width:87.5%">87.5% (7/8)</div></div></div>
      <div class="row"><div class="lbl">+ Reflexion (11.98s)</div><div class="track"><div class="fill b-amber" style="width:87.5%">87.5% (7/8)</div></div></div>
    </div>
    <div class="sub">Insight: Semantic Memory drives the +25% accuracy jump; Reflexion &amp; Compliance Checks are gated selectively to preserve interactive latency.</div>
  </div>
</body></html>"""

# 7. Thank You Slide
thankyou_html = f"""<!DOCTYPE html><html><head><style>{BASE_CSS}
body {{ width: 1333px; height: 750px; background: linear-gradient(135deg, #0b132b 0%, #1c2541 55%, #1e3a8a 100%); color: #ffffff; display: flex; flex-direction: column; align-items: center; justify-content: center; text-align: center; padding: 60px; }}
.badge {{ background: rgba(56,189,248,0.16); border: 1px solid #38bdf8; color: #38bdf8; padding: 8px 22px; border-radius: 999px; font-size: 15px; font-weight: 700; letter-spacing: 1px; margin-bottom: 24px; }}
h1 {{ font-size: 86px; font-weight: 800; letter-spacing: 1px; margin-bottom: 16px; background: linear-gradient(90deg, #ffffff, #38bdf8); -webkit-background-clip: text; -webkit-text-fill-color: transparent; }}
.sub {{ font-size: 24px; color: #cbd5e1; max-width: 860px; line-height: 1.45; margin-bottom: 44px; }}
.caps {{ display: flex; gap: 18px; }}
.cap {{ background: rgba(255,255,255,0.08); border: 1px solid rgba(255,255,255,0.18); border-radius: 14px; padding: 18px 20px; width: 205px; }}
.cap .t {{ font-size: 16px; font-weight: 700; color: #38bdf8; margin-bottom: 6px; }}
.cap .d {{ font-size: 13px; color: #e2e8f0; }}
.foot {{ margin-top: 44px; font-size: 15px; color: #94a3b8; }}
</style></head><body>
  <div class="badge">B.TECH MAJOR PROJECT — DEPT. OF AI &amp; ML — BATCH B14</div>
  <h1>Thank You!</h1>
  <div class="sub"><b>CogniCore</b> — A Local, Personal, Self-Improving Cognitive AI Assistant with Hybrid RAG, Feedback-Rule Learning &amp; Explainable <code>/why</code></div>
  <div class="caps">
    <div class="cap"><div class="t">Softmax Router</div><div class="d">95.8% ML Intent Routing</div></div>
    <div class="cap"><div class="t">SQLite Memory</div><div class="d">Binary BLOBs &amp; Insights</div></div>
    <div class="cap"><div class="t">Hybrid RAG</div><div class="d">BM25 + Dense RRF</div></div>
    <div class="cap"><div class="t">Feedback Loop</div><div class="d">80.0% Post-Feedback</div></div>
    <div class="cap"><div class="t">100% Local</div><div class="d">Ollama + /why Transparency</div></div>
  </div>
  <div class="foot">Questions &amp; Live Demo Ready</div>
</body></html>"""

render_html("proposed_architecture", proposed_html, 1280, 680)
render_html("method1_routing", method1_html, 1200, 640)
render_html("method2_hybrid_rag", method2_html, 1200, 640)
render_html("method3_learning_reflexion", method3_html, 1200, 640)
render_html("results_cards", results_cards_html, 1280, 660)
render_html("results_charts", results_charts_html, 1280, 640)
render_html("thank_you", thankyou_html, 1333, 750)
