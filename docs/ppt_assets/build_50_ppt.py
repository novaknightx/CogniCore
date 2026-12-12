import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from PIL import Image

OUT_PPT = r"C:\Users\dudea\cognitiveOS\CogniCore_B14_Final.pptx"
ASSETS = r"C:\Users\dudea\cognitiveOS\docs\ppt_assets"
DOCS = r"C:\Users\dudea\cognitiveOS\docs"

NAVY = RGBColor(0x0F, 0x17, 0x2A)
BLUE = RGBColor(0x00, 0x70, 0xC0)
BRIGHT_BLUE = RGBColor(0x00, 0xB0, 0xF0)
RED = RGBColor(0xC0, 0x00, 0x00)
DARK_TEXT = RGBColor(0x1E, 0x29, 0x3B)
MUTED = RGBColor(0x47, 0x55, 0x69)
LIGHT_BG = RGBColor(0xF8, 0xFA, 0xFC)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
BORDER = RGBColor(0xCB, 0xD5, 0xE1)
ROW_ALT = RGBColor(0xEF, 0xF6, 0xFF)
GREEN = RGBColor(0x04, 0x78, 0x57)
PURPLE = RGBColor(0x7C, 0x3A, 0xED)
ORANGE = RGBColor(0xEA, 0x58, 0x0C)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
BLANK = prs.slide_layouts[6]

slide_num = 0


def new_slide(title_text=None, subtitle_text=None, footer=True):
    global slide_num
    slide_num += 1
    s = prs.slides.add_slide(BLANK)
    if title_text:
        bar = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.12))
        bar.fill.solid()
        bar.fill.fore_color.rgb = BLUE
        bar.line.fill.background()

        tb = s.shapes.add_textbox(Inches(0.6), Inches(0.28), Inches(12.1), Inches(0.6))
        tf = tb.text_frame
        tf.word_wrap = True
        p = tf.paragraphs[0]
        r = p.add_run()
        r.text = title_text
        r.font.name = "Times New Roman"
        r.font.size = Pt(23)
        r.font.bold = True
        r.font.color.rgb = NAVY

        line = s.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.6), Inches(0.92), Inches(12.1), Inches(0.025))
        line.fill.solid()
        line.fill.fore_color.rgb = BRIGHT_BLUE
        line.line.fill.background()

        if subtitle_text:
            sb = s.shapes.add_textbox(Inches(0.6), Inches(0.98), Inches(12.1), Inches(0.35))
            stf = sb.text_frame
            stf.word_wrap = True
            sp = stf.paragraphs[0]
            sr = sp.add_run()
            sr.text = subtitle_text
            sr.font.name = "Segoe UI"
            sr.font.size = Pt(12)
            sr.font.italic = True
            sr.font.color.rgb = MUTED

    if footer:
        ft = s.shapes.add_textbox(Inches(0.6), Inches(7.1), Inches(10.0), Inches(0.3))
        fp = ft.text_frame.paragraphs[0]
        fr = fp.add_run()
        fr.text = "CogniCore  |  Dept. of AIML, NMREC  |  Batch No. 14"
        fr.font.name = "Segoe UI"
        fr.font.size = Pt(10)
        fr.font.color.rgb = MUTED

        pg = s.shapes.add_textbox(Inches(11.8), Inches(7.1), Inches(0.95), Inches(0.3))
        pp = pg.text_frame.paragraphs[0]
        pp.alignment = PP_ALIGN.RIGHT
        pr = pp.add_run()
        pr.text = f"{slide_num} / 50"
        pr.font.name = "Segoe UI"
        pr.font.size = Pt(10)
        pr.font.bold = True
        pr.font.color.rgb = NAVY
    return s


def add_bullets(slide, left, top, width, height, items, font_size=15.5, space_after=10):
    tb = slide.shapes.add_textbox(Inches(left), Inches(top), Inches(width), Inches(height))
    tf = tb.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        if isinstance(item, tuple):
            lead, body = item
            r1 = p.add_run()
            r1.text = "• " + lead + ": "
            r1.font.name = "Segoe UI"
            r1.font.size = Pt(font_size)
            r1.font.bold = True
            r1.font.color.rgb = NAVY
            r2 = p.add_run()
            r2.text = body
            r2.font.name = "Segoe UI"
            r2.font.size = Pt(font_size)
            r2.font.color.rgb = DARK_TEXT
        else:
            r = p.add_run()
            r.text = "• " + item
            r.font.name = "Segoe UI"
            r.font.size = Pt(font_size)
            r.font.color.rgb = DARK_TEXT
    return tb


def add_cards(slide, cards, top=1.35, cols=2, height=5.4, gap=0.3, body_size=13.5):
    rows = (len(cards) + cols - 1) // cols
    card_w = (12.1 - gap * (cols - 1)) / cols
    card_h = (height - gap * (rows - 1)) / rows
    for idx, (heading, body, accent) in enumerate(cards):
        r = idx // cols
        c = idx % cols
        x = 0.6 + c * (card_w + gap)
        y = top + r * (card_h + gap)
        box = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(card_w), Inches(card_h))
        box.fill.solid()
        box.fill.fore_color.rgb = LIGHT_BG
        box.line.color.rgb = accent
        box.line.width = Pt(1.75)

        tb = slide.shapes.add_textbox(Inches(x + 0.18), Inches(y + 0.14), Inches(card_w - 0.36), Inches(card_h - 0.28))
        tf = tb.text_frame
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        p1.space_after = Pt(5)
        r1 = p1.add_run()
        r1.text = heading
        r1.font.name = "Segoe UI"
        r1.font.size = Pt(15)
        r1.font.bold = True
        r1.font.color.rgb = accent

        p2 = tf.add_paragraph()
        r2 = p2.add_run()
        r2.text = body
        r2.font.name = "Segoe UI"
        r2.font.size = Pt(body_size)
        r2.font.color.rgb = DARK_TEXT


def add_table(slide, headers, rows, col_widths, top=1.28, height=5.5, font_size=11.0):
    table_shape = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(0.6), Inches(top), Inches(sum(col_widths)), Inches(height))
    tbl = table_shape.table
    for ci, w in enumerate(col_widths):
        tbl.columns[ci].width = Inches(w)

    for ci, h in enumerate(headers):
        cell = tbl.cell(0, ci)
        cell.fill.solid()
        cell.fill.fore_color.rgb = BLUE
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.LEFT
        r = p.add_run()
        r.text = h
        r.font.name = "Segoe UI"
        r.font.size = Pt(font_size + 0.5)
        r.font.bold = True
        r.font.color.rgb = WHITE

    for ri, row in enumerate(rows):
        bg = WHITE if ri % 2 == 0 else ROW_ALT
        for ci, val in enumerate(row):
            cell = tbl.cell(ri + 1, ci)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            r = p.add_run()
            r.text = str(val)
            r.font.name = "Segoe UI"
            r.font.size = Pt(font_size)
            r.font.bold = (ci == 0)
            r.font.color.rgb = DARK_TEXT
    return table_shape


def add_centered_picture(slide, img_path, top=1.38, max_w=12.1, max_h=5.55):
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = min(max_w / iw, max_h / ih)
    w = iw * ratio
    h = ih * ratio
    left = (13.333 - w) / 2.0
    slide.shapes.add_picture(img_path, Inches(left), Inches(top), width=Inches(w), height=Inches(h))


# =========================================================
# 1. TITLE SLIDE
# =========================================================
s1 = new_slide(footer=False)
logo_path = os.path.join(ASSETS, "college_logo.jpg")
if os.path.exists(logo_path):
    s1.shapes.add_picture(logo_path, Inches(0.75), Inches(0.32), width=Inches(1.05))

tb1 = s1.shapes.add_textbox(Inches(1.95), Inches(0.38), Inches(10.7), Inches(1.1))
tf1 = tb1.text_frame
p = tf1.paragraphs[0]
p.alignment = PP_ALIGN.CENTER
r = p.add_run()
r.text = "NALLA MALLA REDDY ENGINEERING COLLEGE"
r.font.name = "Times New Roman"
r.font.size = Pt(28)
r.font.bold = True
r.font.color.rgb = RED

p2 = tf1.add_paragraph()
p2.alignment = PP_ALIGN.CENTER
r2 = p2.add_run()
r2.text = "AUTONOMOUS INSTITUTION"
r2.font.name = "Times New Roman"
r2.font.size = Pt(18)
r2.font.bold = True
r2.font.color.rgb = NAVY

tb2 = s1.shapes.add_textbox(Inches(1.95), Inches(1.45), Inches(10.7), Inches(0.85))
p = tb2.text_frame.paragraphs[0]
p.alignment = PP_ALIGN.CENTER
r = p.add_run()
r.text = "Divya Nagar, Ghatkesar, Medchal Dist.\nDepartment of Artificial Intelligence & Machine Learning (AIML)"
r.font.name = "Times New Roman"
r.font.size = Pt(17)
r.font.color.rgb = DARK_TEXT

title_box = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.9), Inches(2.55), Inches(11.5), Inches(1.45))
title_box.fill.solid()
title_box.fill.fore_color.rgb = ROW_ALT
title_box.line.color.rgb = BRIGHT_BLUE
title_box.line.width = Pt(2)

tb3 = s1.shapes.add_textbox(Inches(1.1), Inches(2.75), Inches(11.1), Inches(1.15))
tf3 = tb3.text_frame
tf3.word_wrap = True
p = tf3.paragraphs[0]
p.alignment = PP_ALIGN.CENTER
r = p.add_run()
r.text = "CogniCore: A Cognitive Controller Model for LLMs"
r.font.name = "Times New Roman"
r.font.size = Pt(30)
r.font.bold = True
r.font.color.rgb = BLUE
p_sub = tf3.add_paragraph()
p_sub.alignment = PP_ALIGN.CENTER
r_sub = p_sub.add_run()
r_sub.text = "Local, Personal, Self-Improving Cognitive AI with Hybrid RAG, Feedback Learning & /why Explainability"
r_sub.font.name = "Segoe UI"
r_sub.font.size = Pt(14)
r_sub.font.color.rgb = NAVY

tb4 = s1.shapes.add_textbox(Inches(0.9), Inches(4.45), Inches(6.0), Inches(2.3))
tf4 = tb4.text_frame
for idx, line in enumerate([
    "Presented By: Batch No. 14",
    "DUDE ARAVIND          -   23B61A6680",
    "KOMMU ARAVIND      -   23B61A6689",
    "V VAMSHI KISHORE   -   23B61A66C1",
    "Y MEENAKSHI             -   24b65A6604",
]):
    p = tf4.paragraphs[0] if idx == 0 else tf4.add_paragraph()
    p.space_after = Pt(4)
    r = p.add_run()
    r.text = line
    r.font.name = "Times New Roman"
    r.font.size = Pt(17 if idx == 0 else 15)
    r.font.bold = (idx == 0)
    r.font.color.rgb = NAVY if idx == 0 else DARK_TEXT

tb5 = s1.shapes.add_textbox(Inches(8.2), Inches(5.1), Inches(4.3), Inches(1.4))
tf5 = tb5.text_frame
for idx, line in enumerate(["Guide / Supervisor", "Mrs. D. LAKSHMAN BABU", "Dept. of AIML"]):
    p = tf5.paragraphs[0] if idx == 0 else tf5.add_paragraph()
    p.alignment = PP_ALIGN.RIGHT
    p.space_after = Pt(4)
    r = p.add_run()
    r.text = line
    r.font.name = "Times New Roman"
    r.font.size = Pt(17 if idx == 0 else 15)
    r.font.bold = (idx == 0)
    r.font.color.rgb = NAVY if idx == 0 else DARK_TEXT


# =========================================================
# 2. OUTLINE
# =========================================================
s2 = new_slide("OUTLINE", "Complete 50-Slide Final Presentation Roadmap — CogniCore (Batch 14)")
add_cards(s2, [
    ("1. Foundations & Literature (Slides 3–18)", "\n".join([
        "• Abstract, Introduction & Motivation",
        "• Problem Statement, Objectives & Research Gap",
        "• Existing Design vs. 5-Layer Proposed System",
        "• Techniques Used, Feature Extraction & Knowledge Sources",
        "• Literature Review (16 Curated 2025–2026 Papers)",
    ]), BLUE),
    ("2. Core Methods & Working (Slides 19–28)", "\n".join([
        "• Method 1: Softmax ML Intent Routing + Math",
        "• Method 2: Hybrid RAG (BM25 + Dense RRF)",
        "• Method 3: Feedback-Rule Learning & Consolidation",
        "• System Architecture, Brain Flow & 7-Stage Working",
    ]), GREEN),
    ("3. Implementation & Stack (Slides 29–39)", "\n".join([
        "• Live Web UI Screenshots (/why, Brain Flow, Memory, Bench)",
        "• Component Deep-Dive & Storage Engineering (BLOBs)",
        "• Real-Time Applications, Tech Stack & Innovations",
        "• Advantages, Disadvantages & Engineering Challenges",
    ]), PURPLE),
    ("4. Testing, Benchmarks & Results (Slides 40–50)", "\n".join([
        "• Automated Unit Test Suite (10/10 Passing)",
        "• Learning Curve, Confusion Matrix & F1 (95.8%)",
        "• Hybrid RAG R@3/MRR, Feedback (15%→80%) & Ablation",
        "• Discussion, Conclusion, Future Scope & References",
    ]), ORANGE),
], top=1.4, cols=2, height=5.3, body_size=13)


# =========================================================
# 3. ABSTRACT
# =========================================================
s3 = new_slide("ABSTRACT")
abs_box = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(1.3), Inches(12.1), Inches(4.1))
abs_box.fill.solid()
abs_box.fill.fore_color.rgb = LIGHT_BG
abs_box.line.color.rgb = BORDER
tb = s3.shapes.add_textbox(Inches(0.85), Inches(1.5), Inches(11.6), Inches(3.7))
tf = tb.text_frame
tf.word_wrap = True
p = tf.paragraphs[0]
p.line_spacing = 1.35
r = p.add_run()
r.text = (
    "Large Language Models (LLMs) generate fluent text but operate as stateless, single-pass pattern generators that "
    "forget user context after every session and cannot adapt to explicit user corrections without retraining. "
    "CogniCore is a 100% local, privacy-preserving cognitive controller layer built on top of Ollama (qwen3:1.7b and "
    "nomic-embed-text) and a custom SQLite memory engine. It coordinates: (1) a trained Softmax ML intent router "
    "(95.8% accuracy) with a 0.0s fast path for greetings and personal recall; (2) a Hippocampus memory store using "
    "compact float32 binary BLOBs, semantic deduplication, and usage-weighted consolidation; (3) a Neocortex Hybrid RAG "
    "pipeline combining sparse BM25 and dense cosine search via Reciprocal Rank Fusion (0.917 Recall@3) over local "
    ".txt, .md, and .pdf files; and (4) a Feedback-Rule Learning & Reflexion loop that boosts task pass rates from "
    "15.0% to 80.0% across 20 evaluation queries while exposing every decision transparently via /why."
)
r.font.name = "Segoe UI"
r.font.size = Pt(16)
r.font.color.rgb = DARK_TEXT

kw = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(5.65), Inches(12.1), Inches(1.0))
kw.fill.solid()
kw.fill.fore_color.rgb = ROW_ALT
kw.line.color.rgb = BLUE
ktb = s3.shapes.add_textbox(Inches(0.85), Inches(5.82), Inches(11.6), Inches(0.7))
kp = ktb.text_frame.paragraphs[0]
kr1 = kp.add_run()
kr1.text = "Keywords: "
kr1.font.name = "Segoe UI"
kr1.font.size = Pt(15)
kr1.font.bold = True
kr1.font.color.rgb = NAVY
kr2 = kp.add_run()
kr2.text = "CogniCore, Cognitive Controller, Local LLM, Ollama, Softmax Intent Routing, Hybrid RAG, RRF, Feedback-Rule Learning, Reflexion, /why Explainability"
kr2.font.name = "Segoe UI"
kr2.font.size = Pt(14.5)
kr2.font.color.rgb = DARK_TEXT


# =========================================================
# 4. INTRODUCTION
# =========================================================
s4 = new_slide("INTRODUCTION", "Evolution from Stateless LLMs to Modular Cognitive Controllers")
add_bullets(s4, 0.7, 1.4, 11.9, 5.3, [
    ("Power & Limits of Raw LLMs", "LLMs understand and generate human-like text, but respond in a single pass without persistent personal memory or self-evaluation."),
    ("Privacy & Offline Ownership", "Personal goals, study notes, and private conversations should stay on the user's own laptop rather than external cloud APIs."),
    ("CogniCore Architecture", "Adds a modular cognitive controller on top of Ollama (qwen3:1.7b + nomic-embed-text) with routing, memory, knowledge retrieval, synthesis, and reflection."),
    ("Zero-Framework Engineering", "Built cleanly in Python 3.13 + SQLite without heavy abstractions like LangChain or ChromaDB—every vector, rank, and route is inspectable."),
    ("Explainable by Design", "Every response surfaces exact memories, [filename] citations, mandatory feedback rules, and router confidence via /why."),
], font_size=16.5, space_after=15)


# =========================================================
# 5. MOTIVATION
# =========================================================
s5 = new_slide("MOTIVATION", "Why Do We Need CogniCore?")
add_cards(s5, [
    ("1. Session Amnesia in Normal LLMs", "Plain local LLMs (e.g., raw Ollama) score 0/4 on cross-session personal recall—every chat starts from scratch.", RED),
    ("2. Cloud Privacy & API Costs", "Sending personal notes, goals, and private data to cloud chatbots raises privacy concerns and recurring API costs.", BLUE),
    ("3. No Feedback Adaptation", "Standard chatbots do not convert user corrections ('that was wrong') into enforceable rules for future turns.", GREEN),
    ("4. Black-Box Opacity", "Users cannot tell whether an answer came from their own PDFs, a remembered preference, or model hallucination.", PURPLE),
], top=1.45, cols=2, height=5.2)


# =========================================================
# 6. PROBLEM STATEMENT
# =========================================================
s6 = new_slide("PROBLEM STATEMENT", "Core Technical Bottlenecks Identified in Existing LLM Systems")
add_cards(s6, [
    ("P1. Stateless Single-Step Generation", "Existing LLMs behave as statistical pattern generators without persistent memory, structured planning, or self-reflection across conversations.", BLUE),
    ("P2. Brittle Keyword Intent Routing", "Rule/regex routers fail on paraphrased queries (only 62.5% accuracy), either wasting LLM calls on greetings or skipping retrieval.", ORANGE),
    ("P3. Single-Mode Retrieval Gaps", "Keyword-only search misses paraphrases; dense-only search misses exact formulas/syntax; neither enforces grounded [file] citations.", GREEN),
    ("P4. No Closed-Loop Feedback Learning", "Storing raw chat logs does not prevent repeated mistakes unless negative feedback is turned into strict, verified behavioral rules.", RED),
], top=1.45, cols=2, height=5.2)


# =========================================================
# 7. OBJECTIVES
# =========================================================
s7 = new_slide("PROJECT OBJECTIVES", "Measurable Engineering Goals of the Revised CogniCore System")
add_bullets(s7, 0.7, 1.4, 11.9, 5.3, [
    ("1. Persistent Personal Memory", "Store facts, goals, preferences, episodes, and insights in SQLite using compact float32 binary BLOBs with usage-weighted recall."),
    ("2. Trained Semantic Intent Routing", "Replace regex routing with a Softmax ML classifier over 768-d embeddings + a 0.0s fast path for greetings and personal lookups."),
    ("3. Grounded Hybrid Knowledge (RAG)", "Retrieve relevant .txt, .md, and .pdf chunks via Sparse BM25 + Dense cosine search fused with Reciprocal Rank Fusion (RRF)."),
    ("4. Feedback-Rule Learning & Reflexion", "Convert negative feedback into Mandatory Feedback Rules checked by a PASS/FIX compliance gate, plus /deep Reflexion self-review."),
    ("5. Offline Privacy & Transparency", "Execute 100% locally via Ollama with zero-LLM secret redaction (cos/redact.py), /why explainability, and side-by-side baseline comparison."),
], font_size=16, space_after=14)


# =========================================================
# 8. RESEARCH GAP
# =========================================================
s8 = new_slide("RESEARCH GAP", "Comparing Existing Paradigms Against CogniCore")
add_table(s8,
    ["System / Paradigm", "Offline & Private", "Persistent Memory", "Hybrid RAG", "Feedback Rule Learning", "/why Transparency"],
    [
        ["Cloud Chatbots (ChatGPT / Gemini)", "No (Cloud)", "Partial", "Cloud-only", "No strict rules", "Black box"],
        ["Plain Local LLM (Ollama CLI)", "Yes (100%)", "No (0/4)", "No", "No", "No"],
        ["Standard RAG Pipelines", "Optional", "No user state", "Often dense-only", "No", "Partial"],
        ["Heavy Agent Frameworks (LangChain)", "Complex setup", "External Vector DB", "Plugin-dependent", "No built-in loop", "Trace logs only"],
        ["CogniCore (Final Revised)", "Yes (100%)", "SQLite BLOBs + Insights", "BM25 + Dense RRF", "Mandatory Rules + Retry", "Inline /why + Compare"],
    ],
    [3.1, 1.6, 2.0, 1.8, 1.9, 1.7],
    top=1.4, height=4.9, font_size=12.5
)


# =========================================================
# 9. EXISTING DESIGN & LIMITATIONS
# =========================================================
s9 = new_slide("EXISTING DESIGN & ITS LIMITATIONS", "Why Standard Single-Pass & Naive Local Pipelines Fall Short")
add_bullets(s9, 0.7, 1.4, 11.9, 5.2, [
    ("Stateless Single-Pass Prompting", "User query goes directly to the LLM; once the session closes, name, goals, preferences, and corrections vanish (0/4 recall)."),
    ("Unfiltered Execution Overhead", "Every input—even 'hi' or 'what is my goal?'—triggers full LLM generation, wasting GPU cycles and latency."),
    ("Naive SQL LIKE or Heavy Frameworks", "Basic SQLite LIKE misses semantic paraphrases, while LangChain/ChromaDB stacks add heavy external dependencies."),
    ("Unverified Feedback & Hallucinations", "Without mandatory rule injection and [filename] source citations, small local models ignore prior corrections."),
], font_size=16.5, space_after=16)


# =========================================================
# 10. PROPOSED SYSTEM
# =========================================================
s10 = new_slide("PROPOSED SYSTEM", "5-Layer CogniCore Architecture (100% Local Python + SQLite + Ollama)")
add_centered_picture(s10, os.path.join(ASSETS, "proposed_architecture.png"))


# =========================================================
# 11. TECHNIQUES USED & PURPOSE
# =========================================================
s11 = new_slide("TECHNIQUES USED & PURPOSE", "Core Cognitive & Machine Learning Mechanisms in CogniCore")
add_table(s11,
    ["Technique / Module", "Implementation Mechanism", "Purpose in CogniCore"],
    [
        ["Semantic Intent Router", "SoftmaxClassifier (Multinomial Logistic Regression on 768-d embeddings)", "Routes queries into greeting, chat, answer, plan (95.8% acc) + 0.0s fast path"],
        ["Passive Learner & Redactor", "Regex profile/fact extractor + cos/redact.py", "Captures name, goals & style in 0 LLM calls while masking API keys/secrets"],
        ["Hippocampus Memory", "SQLite float32 BLOBs + cosine × importance × recency × usage", "Stores facts, insights, feedback rules & episodes with semantic deduplication"],
        ["Neocortex Hybrid RAG", "Custom Sparse BM25 + Dense nomic-embed-text + RRF", "Retrieves .txt, .md, and .pdf knowledge chunks with [filename] citations"],
        ["Token-Budgeted Brain", "3,600-char structured prompt -> Ollama qwen3:1.7b", "Synthesizes personalized answers prioritizing Mandatory Feedback Rules"],
        ["Reflexion & Compliance", "PASS/FIX rule check + auto-retry; /deep Draft-Review-Rewrite", "Ensures answers obey user corrections and refines complex plans"],
        ["Insight Consolidation", "Periodic qwen3:1.7b summarization every 6 episodes + decay", "Distills durable behavioral insights and prunes unused low-value memories"],
    ],
    [2.7, 4.6, 4.8], top=1.32, height=5.45, font_size=11.5
)


# =========================================================
# 12. FEATURE EXTRACTION
# =========================================================
s12 = new_slide("FEATURE EXTRACTION", "Multi-Modal Cognitive Signals Extracted Per Turn")
add_cards(s12, [
    ("1. Profile & Personal Facts (0 LLM)", "Extracts name, career goal, and response style ('concise', 'detailed') via regex patterns without calling Ollama.", BLUE),
    ("2. 768-d Semantic Vectors", "Encodes every query, memory, feedback rule, and document chunk using local nomic-embed-text embeddings.", PURPLE),
    ("3. Memory Utility Signals", "Tracks importance (0.1–0.95), recency decay, and access_count reinforcement to rank the most useful context.", GREEN),
    ("4. Intent Probability Distribution", "Softmax classifier outputs calibrated class probabilities across greeting, chat, answer, and plan.", ORANGE),
], top=1.45, cols=2, height=5.2, body_size=14)


# =========================================================
# 13. KNOWLEDGE SOURCES
# =========================================================
s13 = new_slide("KNOWLEDGE SOURCES & INGESTION", "Unified Local Knowledge Pipeline (.txt, .md, .pdf & SQLite)")
add_bullets(s13, 0.7, 1.4, 11.9, 5.2, [
    ("Local Text & Markdown Files (data/*.txt, *.md)", "Study notes such as ai.txt, physics.txt, and python.txt are automatically chunked and indexed into 34+ searchable passages."),
    ("Local PDF Documents (pypdf)", "Users can upload .pdf files directly in the Web UI (Notes & Bench) or place them in data/; pages are extracted and chunked cleanly."),
    ("Persistent KB Embedding Cache (data/kb_cache.json)", "Pre-computed 768-d dense vectors are cached on disk so startup avoids re-embedding unchanged files."),
    ("Episodic & Synthesized Memory (SQLite)", "Past Q&A episodes, Mandatory Feedback Rules, and distilled Insights act as dynamic personal knowledge."),
    ("Explicit File Inspection (/read <filename>)", "Allows direct reading of any document in data/ without relying solely on top-k chunk retrieval."),
], font_size=16, space_after=14)


# =========================================================
# 14. LITERATURE REVIEW DIVIDER
# =========================================================
s14 = new_slide(footer=True)
bg = s14.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.0))
bg.fill.solid()
bg.fill.fore_color.rgb = NAVY
bg.line.fill.background()
tb = s14.shapes.add_textbox(Inches(1.0), Inches(2.5), Inches(11.3), Inches(2.0))
p = tb.text_frame.paragraphs[0]
p.alignment = PP_ALIGN.CENTER
r = p.add_run()
r.text = "LITERATURE REVIEW"
r.font.name = "Times New Roman"
r.font.size = Pt(46)
r.font.bold = True
r.font.color.rgb = BRIGHT_BLUE
p2 = tb.text_frame.add_paragraph()
p2.alignment = PP_ALIGN.CENTER
r2 = p2.add_run()
r2.text = "16 Peer-Reviewed Papers (2025–2026) + Foundational Agentic AI Works"
r2.font.name = "Segoe UI"
r2.font.size = Pt(18)
r2.font.color.rgb = WHITE


# =========================================================
# 15-18. LITERATURE REVIEW TABLES (16 PAPERS)
# =========================================================
lit_cols = [0.6, 2.2, 3.0, 4.3, 2.0]
lit_hdrs = ["S.No", "Authors", "Paper Title", "Relevance to CogniCore", "Publication"]

add_table(new_slide("LITERATURE REVIEW (1/4)"), lit_hdrs, [
    ["1", "Debtoru Chatterjee, Niladri Chatterjee", "Evaluation of RAG-based LLMs: Case Study in Insurgency Domain", "Evaluates RAG and LLM-based judging; directly relevant to CogniCore's Knowledge Retrieval & verification.", "Intelligent Data Analysis, 2026 (IIT Delhi)"],
    ["2", "S. S. Sivakumar, S. P. Meenakshi", "Resource-efficient RAG for Indian Lok Sabha Dataset", "Uses Sentence-BERT & retrieval with LLMs to reduce context limits on local/resource-constrained hardware.", "Frontiers in AI, 2026 (VIT India)"],
    ["3", "Rathinasamy Muthusami, Kandhasamy Saritha", "Hybrid Retrieval Generation for Structured Reasoning with LLMs", "Combines retrieval approaches for structured reasoning; closely matches CogniCore's Hybrid RAG + Reasoning.", "Discover AI, 2026 (Tamil Nadu, India)"],
    ["4", "G. Kirubavathi, M. Gopi, K. S. Vidhun", "VG-RAG: Verification-Gated Retrieval-Augmented Generation", "Introduces verification before generation; aligns with CogniCore's Reflexion & compliance checking.", "Scientific Reports, 2026 (Amrita, India)"],
], lit_cols, top=1.3, height=5.55, font_size=10.5)

add_table(new_slide("LITERATURE REVIEW (2/4)"), lit_hdrs, [
    ["5", "Priyodip Sanyal, Kumud Rathore, R. Vijaya Arjunan", "RAGMail: Cloud-Based RAG for Reducing Hallucinations", "Demonstrates grounding LLM outputs in external documents to improve factual reliability.", "Scientific Reports, 2026 (MIT Manipal)"],
    ["6", "Pooja Deshmukh, Bhairavi Patil, Savari Nikumbh, Divya Shinkar", "RAG for LLMs: Architectures, Applications, and Challenges", "Surveys RAG architectures & hallucination reduction; foundation for CogniCore's Neocortex module.", "J. Adv. Research in Comp. Linguistics, 2026"],
    ["7", "Abhinav P. M., Ojasva Saxena, Oswald C., Parameswari Krishnamurthy", "The Riddle of Reflection: Multilingual LLMs Using Indian Riddles", "Shows strong initial generation does not guarantee self-correction, motivating explicit Reflection.", "LREC 2026"],
    ["8", "Shrey Ganatra, Pushpak Bhattacharyya et al.", "Grahak-Nyay: Consumer Grievance Redressal through LLMs", "Applies open-source LLMs + RAG to real-world domain retrieval for reliable user assistance.", "arXiv 2025 (IIT Bombay)"],
], lit_cols, top=1.3, height=5.55, font_size=10.5)

add_table(new_slide("LITERATURE REVIEW (3/4)"), lit_hdrs, [
    ["9", "Michael DeBellis, Nivedita Dutta, Jacob Gino, Aadarsh Balaji", "Integrating Ontologies and LLMs to Implement RAG", "Demonstrates structured knowledge retrieval; relevant to CogniCore's organized knowledge store.", "Applied Ontology, Vol. 19(4), 2025"],
    ["10", "Abhinav P. M., Ojasva Saxena et al.", "Self-Awareness & Mistake Identification in LLMs", "Highlights self-awareness limits, supporting CogniCore's explicit PASS/FIX gate and /deep review.", "LREC 2026"],
    ["11", "Taylor Webb, Shanka Subhra Mondal, Ida Momennejad", "A Brain-Inspired Agentic Architecture to Improve Planning", "Proposes brain-inspired modular architecture (conflict monitoring, planning, coordination) like CogniCore.", "Nature Communications, 2025"],
    ["12", "Baoxue Li, Chunhui Zhao", "Self-Reflection Enhances LLMs Towards Substantial Academic Response", "Dual-loop reflection storing past critiques for future reasoning—mirrors CogniCore's Feedback Rules.", "npj Artificial Intelligence, 2025"],
], lit_cols, top=1.3, height=5.55, font_size=10.5)

add_table(new_slide("LITERATURE REVIEW (4/4)"), lit_hdrs, [
    ["13", "Lingyu Li et al.", "Reflection-Bench: Evaluating Epistemic Agency in LLMs", "Benchmarks memory, belief updating & meta-reflection, showing raw LLMs need external cognitive control.", "ICML 2025 (PMLR Vol. 267)"],
    ["14", "Liping Liu et al.", "Instruct-of-Reflection: Iterative Reflection via Dynamic-Meta Instruction", "Dynamic iterative reflection (refresh, stop, select) relevant to CogniCore's self-evaluation loop.", "NAACL 2025"],
    ["15", "Yao et al.", "Why Retrieval is Not Enough: Structured Memory Scheduling for LLMs", "Schedules semantic & episodic memory via router/planner—directly aligned with CogniCore's controller.", "Data Science & Engineering, 2026"],
    ["16", "Yujiao Huang, Ling Yang, Xu-Hua Yang, Xinli Xu", "RAG for Multi-Hop QA Based on Structured Planning", "Shows structured planning before retrieval reduces noise and improves multi-hop reasoning.", "ACM TKDD, 2026"],
], lit_cols, top=1.3, height=5.55, font_size=10.5)


# =========================================================
# 19-20. METHOD 1 + DEEP DIVE
# =========================================================
s19 = new_slide("METHOD - 1: SEMANTIC INTENT ROUTING", "Trained Softmax Classifier over 768-d nomic-embed-text Embeddings")
add_centered_picture(s19, os.path.join(ASSETS, "method1_routing.png"))

s20 = new_slide("METHOD - 1 DEEP DIVE: SOFTMAX CLASSIFIER MATH", "Pure-Python Multinomial Logistic Regression (cos/classifier.py)")
add_cards(s20, [
    ("Input & Normalization", "• Query x is embedded via Ollama nomic-embed-text into 768-d vector e.\n• L2-normalized: e_norm = e / ||e||_2 for scale-invariant cosine geometry.\n• Trained on 68 labeled examples across 4 intents (17 per class).", BLUE),
    ("Optimization & Loss", "• Model: P(y=c | e) = softmax(W·e + b).\n• Trained with Cross-Entropy Loss + L2 regularization over 10 epochs.\n• Loss converged from 1.3863 -> 0.3755 (100% training accuracy).", GREEN),
    ("Persistence & Fast Path", "• Learned weights saved to data/intent_model.json (instant reload).\n• 'greeting' triggers 0.0s Fast Path (0 LLM calls).\n• Regex fallback (_regex_route) activates if Ollama embeddings are offline.", PURPLE),
    ("Measured Routing Gain", "• Regex Baseline: 15/24 (62.5%) | Macro-F1: 0.5701.\n• Softmax ML Router: 23/24 (95.8%) | Macro-F1: 0.9581.\n• Perfect 1.0000 F1 on both 'plan' and 'answer' classes.", ORANGE),
], top=1.42, cols=2, height=5.3, body_size=13.5)


# =========================================================
# 21-22. METHOD 2 + DEEP DIVE
# =========================================================
s21 = new_slide("METHOD - 2: HYBRID RAG RETRIEVAL", "Sparse BM25 + Dense Cosine Embeddings Fused with Reciprocal Rank Fusion")
add_centered_picture(s21, os.path.join(ASSETS, "method2_hybrid_rag.png"))

s22 = new_slide("METHOD - 2 DEEP DIVE: BM25 + DENSE RRF SCORING", "Why Dual-Path Retrieval Beats Single-Mode Search (cos/knowledge.py)")
add_cards(s22, [
    ("Sparse Path: Custom BM25", "• Tokenizes query & chunks; scores exact term matches with IDF weighting.\n• Term-frequency saturation (k1=1.5) & length normalization (b=0.75).\n• Excels on formulas (F = ma) and exact keywords (dict, venv).", BLUE),
    ("Dense Path: Semantic Cosine", "• Compares 768-d nomic-embed-text query vector against cached chunk vectors.\n• Excels on paraphrased queries (e.g., 'memorize noise' -> overfitting).\n• Achieved 0.9167 MRR on the 12-query retrieval suite.", PURPLE),
    ("Reciprocal Rank Fusion (RRF)", "• Score(d) = Σ 1 / (60 + rank_i(d)) across BM25 and Dense lists.\n• Scale-free rank fusion—no brittle score normalization needed.\n• Combines exact lexical hits with conceptual semantic matches.", ORANGE),
    ("Grounded [filename] Citations", "• Top chunks injected into Brain prompt with [ai.txt] / [pdf] tags.\n• Web UI renders clickable citation badges linking back to source files.\n• Achieved 11/12 (91.7%) Recall@3 on the retrieval benchmark.", GREEN),
], top=1.42, cols=2, height=5.3, body_size=13.5)


# =========================================================
# 23-24. METHOD 3 + DEEP DIVE
# =========================================================
s23 = new_slide("METHOD - 3: FEEDBACK-RULE LEARNING & CONSOLIDATION", "From Passive Storage to Measurable Post-Feedback Improvement")
add_centered_picture(s23, os.path.join(ASSETS, "method3_learning_reflexion.png"))

s24 = new_slide("METHOD - 3 DEEP DIVE: COMPLIANCE GATE & INSIGHTS", "How CogniCore Learns Like a Human Without Retraining Weights")
add_cards(s24, [
    ("Mandatory Feedback Rules (0.95)", "• When user clicks 👎 + gives a reason, CogniCore stores a high-importance (0.95) rule and demotes the bad episode (0.1).\n• Matching rules are injected at the very top of Brain's 3,600-char prompt.", RED),
    ("PASS / FIX Compliance Gate", "• Before returning a draft when rules apply, engine.py checks rule compliance.\n• If verdict is FIX, CogniCore automatically rewrites once (13 retries in 20-Q eval).", PURPLE),
    ("Episode-to-Insight Consolidation", "• Inspired by Generative Agents (2023): every 6 episodes, qwen3:1.7b synthesizes recurring patterns into durable Insights (0.85).\n• Unused low-importance items decay over time.", GREEN),
    ("Measurable 20-Q Proof", "• Pass rate jumped from 3/20 (15.0%) before feedback to 16/20 (80.0%) after feedback.\n• Fixed 15/17 (88.2%) missed cases with only 2 regressions.", BLUE),
], top=1.42, cols=2, height=5.3, body_size=13.5)


# =========================================================
# 25-28. SYSTEM WORKFLOW & 7-STAGE WORKING
# =========================================================
s25 = new_slide("SYSTEM WORKFLOW OVERVIEW", "End-to-End Request Lifecycle in CogniCore")
add_centered_picture(s25, os.path.join(DOCS, "architecture_workflow.png"))

s26 = new_slide("COGNITIVE BRAIN WORKFLOW", "Brain-Inspired Mapping: Hippocampus, Neocortex, Brain Synthesis & Metacognition")
add_centered_picture(s26, os.path.join(DOCS, "cognitive_brain_workflow.png"))

s27 = new_slide("HOW COGNICORE WORKS — STAGES 1 TO 4", "From User Input to Token-Budgeted Brain Synthesis")
add_bullets(s27, 0.7, 1.4, 11.9, 5.2, [
    ("Stage 1 — Passive Learner (cos/learning.py)", "Scans input for name, career goals, and response style preferences in 0 LLM calls; masks API keys/secrets via cos/redact.py before saving to SQLite."),
    ("Stage 2 — Softmax Intent Router (cos/controller.py)", "Embeds query with nomic-embed-text (768-d) and classifies intent (greeting / chat / answer / plan) with regex fallback."),
    ("Stage 3a — 0.0s Fast Path", "Greetings and direct self-lookups ('What is my goal?') resolve immediately from SQLite profile/facts with 0 Ollama calls."),
    ("Stage 3b — Parallel Context Retrieval", "Fetches Hippocampus memories (facts, insights, feedback rules, episodes) + Neocortex Hybrid RAG chunks ([filename] citations)."),
    ("Stage 4 — Brain Synthesis (cos/brain.py)", "Constructs a 3,600-char token-budgeted prompt prioritizing Mandatory Feedback Rules and streams tokens from local qwen3:1.7b."),
], font_size=15.5, space_after=14)

s28 = new_slide("HOW COGNICORE WORKS — STAGES 5 TO 7", "Metacognition, Explainable Output & Consolidation Loop")
add_bullets(s28, 0.7, 1.4, 11.9, 5.2, [
    ("Stage 5 — Metacognition & Compliance (cos/engine.py)", "When feedback rules apply, runs a PASS/FIX check and auto-rewrites on FIX. When /deep is enabled, executes Draft -> Critique -> Rewrite (Reflexion)."),
    ("Stage 6 — SSE Streaming & /why Transparency", "Streams response tokens and live 6-stage pipeline indicators to the Web UI, attaching inline context badges (router confidence, facts, rules, [file] citations)."),
    ("Stage 7a — Explicit Feedback Loop (👍 / 👎)", "👍 boosts episode importance to 0.9; 👎 demotes the bad reply to 0.1 and saves the user's correction as a 0.95-importance Mandatory Rule."),
    ("Stage 7b — Periodic Consolidation & Hygiene", "Every 6 episodes, qwen3:1.7b distills durable Insights (0.85), reinforces accessed memories (access_count), decays unused items, and prunes old episodes (max 200)."),
], font_size=15.5, space_after=16)


# =========================================================
# 29-32. LIVE COGNICORE WEB UI SCREENSHOTS
# =========================================================
s29 = new_slide("IMPLEMENTATION — WEB UI: CHAT & /why INSPECTOR", "Live Streaming Assistant, 6-Stage Pipeline Bar & Reasoning Trace")
add_centered_picture(s29, os.path.join(ASSETS, "webui_chat_why.png"))

s30 = new_slide("IMPLEMENTATION — WEB UI: LIVE BRAIN FLOW", "Interactive 4-Column Animated Cognitive Pipeline (Ollama + SQLite + RAG)")
add_centered_picture(s30, os.path.join(ASSETS, "webui_brain_flow.png"))

s31 = new_slide("IMPLEMENTATION — WEB UI: NOTES & BENCHMARKS", "Live Benchmark Evidence Panel & Hybrid RAG Document Uploader (.pdf/.md/.txt)")
add_centered_picture(s31, os.path.join(ASSETS, "webui_notes_bench.png"))

s32 = new_slide("IMPLEMENTATION — WEB UI: MEMORY & CONSOLIDATION", "User Profile, Synthesized Insights, Feedback Lessons & JSON Export/Import")
add_centered_picture(s32, os.path.join(ASSETS, "webui_memory.png"))


# =========================================================
# 33-35. COMPONENT DEEP-DIVE & STORAGE ENGINEERING
# =========================================================
s33 = new_slide("COMPONENT DEEP-DIVE (1/2)", "Control, Memory & Privacy Subsystems")
add_cards(s33, [
    ("cos/classifier.py & cos/controller.py", "• Pure-Python Multinomial Logistic Regression (L2 reg, 68 train samples)\n• Persists weights to data/intent_model.json\n• 0.0s fast-path bypass for greetings", BLUE),
    ("cos/memory.py (Hippocampus)", "• SQLite binary float32 BLOBs (struct.pack) for 768-d vectors\n• Composite score: cosine × importance × recency × usage\n• Manages sessions, chat_messages, facts, insights, rules & episodes", GREEN),
    ("cos/redact.py (Zero-LLM Privacy)", "• Regex secret scanner masks API keys, JWTs, bearer tokens & passwords\n• Executes before any text is written to SQLite\n• Zero latency overhead", RED),
    ("cos/engine.py (CogniCore Core)", "• Orchestrates 7-stage pipeline + plain_ask() baseline\n• Runs PASS/FIX rule compliance retry & /deep Reflexion\n• Triggers Generative-Agents consolidation every 6 episodes", PURPLE),
], top=1.42, cols=2, height=5.3)

s34 = new_slide("COMPONENT DEEP-DIVE (2/2)", "Knowledge, Brain, Learning & Web Server")
add_cards(s34, [
    ("cos/knowledge.py (Neocortex RAG)", "• Custom BM25 + Dense nomic-embed-text fused via RRF\n• Ingests .txt, .md, and .pdf (pypdf) with [filename] tags\n• Persistent data/kb_cache.json avoids re-embedding", BLUE),
    ("cos/brain.py (Synthesis Engine)", "• Enforces MAX_SYSTEM_CHARS = 3600 budget\n• Places Mandatory Feedback Rules at highest prompt priority\n• Streams responses from local Ollama qwen3:1.7b", GREEN),
    ("cos/learning.py (Adaptive Loop)", "• Passive regex extraction of name, goals, and style\n• Explicit Remember that... / Forget... commands\n• Stores 👎 corrections as 0.95-importance rules", PURPLE),
    ("web.py & main.py (UI / CLI)", "• ThreadingHTTPServer with SSE token & stage streaming\n• Multi-session chat switcher, PDF upload, Compare Mode\n• Animated 4-column Brain Flow visualizer & /why drawer", ORANGE),
], top=1.42, cols=2, height=5.3)

s35 = new_slide("STORAGE ENGINEERING & MEMORY HYGIENE", "How CogniCore Scales Vector Memory Inside a Single SQLite File")
add_cards(s35, [
    ("1. Binary float32 BLOB Vectors", "Replaced bloated JSON text arrays with struct.pack('768f', ...) binary BLOBs—cutting vector storage size by ~4x and speeding deserialization.", BLUE),
    ("2. Semantic Deduplication", "Before inserting a new fact, cosine similarity (>0.92) merges near-duplicate memories instead of cluttering SQLite.", GREEN),
    ("3. Usage Reinforcement & Decay", "Retrieved memories increment access_count and update last_accessed; decay_unused() gradually lowers unused low-importance items.", PURPLE),
    ("4. Episode Pruning & JSON Backup", "Automatic pruning caps episodes (max_episodes=200), while export_json() / import_json() enable full portable backups.", ORANGE),
], top=1.45, cols=2, height=5.2, body_size=14)


# =========================================================
# 36-39. APPLICATIONS, TECH STACK, INNOVATIONS, CHALLENGES
# =========================================================
s36 = new_slide("REAL-TIME APPLICATIONS", "Practical Domains Where CogniCore Excels")
add_cards(s36, [
    ("Education & Study Companion", "Adapts explanations to student level, ingests lecture PDFs/notes, and cites exact source files.", BLUE),
    ("Career & Goal Guidance", "Remembers long-term career goals, tracks progress across sessions, and tailors study roadmaps.", GREEN),
    ("Personal Productivity Assistant", "Maintains tasks, preferences, and formatting rules without repeating instructions every chat.", PURPLE),
    ("Offline Private Research", "Queries sensitive local documents and notes 100% offline with zero cloud data leakage.", ORANGE),
], top=1.45, cols=2, height=5.2, body_size=14.5)

s37 = new_slide("TOOLS USED & ACTUAL TECHNOLOGY STACK", "100% Custom Local Implementation (No LangChain or ChromaDB)")
add_table(s37,
    ["Category", "Technology / Tool", "Role in CogniCore"],
    [
        ["Language & Runtime", "Python 3.13 (venv)", "Core modular engine, ML math, HTTP server & unit tests"],
        ["Local LLM & Embeddings", "Ollama (qwen3:1.7b & nomic-embed-text)", "Offline text synthesis (1.7B) and 768-d semantic embeddings"],
        ["Intent Classification", "Custom SoftmaxClassifier (Pure Python)", "Multinomial Logistic Regression routing queries in 4 classes"],
        ["Memory Storage", "SQLite3 + struct.pack float32 BLOBs", "Persistent storage for facts, insights, rules, episodes & chats"],
        ["Knowledge Retrieval", "Custom BM25 + Dense RRF + pypdf", "Hybrid lexical + semantic RAG over .txt, .md, and .pdf files"],
        ["Web Server & UI", "ThreadingHTTPServer + HTML/CSS/JS + SSE", "Real-time streaming UI, Brain Flow visualizer & Compare Mode"],
        ["Dev, Privacy & QA", "VS Code, Git/GitHub, cos/redact.py, unittest", "Version control, secret masking & 10-test automated suite"],
    ],
    [2.5, 4.1, 5.5], top=1.35, height=5.4, font_size=12
)

s38 = new_slide("DESIGN INNOVATIONS & UNIQUE DIFFERENTIATORS", "What Makes CogniCore Stand Out")
add_cards(s38, [
    ("0.0s Fast-Path Bypass", "Greetings and direct personal memory lookups resolve directly from SQLite in 0.0s with 0 LLM calls.", BLUE),
    ("Mandatory Feedback Rules + Retry", "Negative feedback writes a 0.95-priority rule checked by a PASS/FIX gate that auto-rewrites non-compliant drafts.", GREEN),
    ("Vector Search Without Vector DBs", "768-d vectors stored as compact binary BLOBs inside a single SQLite file—zero Docker or ChromaDB overhead.", PURPLE),
    ("Built-in /why & Compare Mode", "Users inspect exact retrieved facts, [file] citations, and rules, and compare CogniCore vs. Plain Ollama side-by-side.", ORANGE),
], top=1.45, cols=2, height=5.2, body_size=14)

s39 = new_slide("ADVANTAGES, DISADVANTAGES & CHALLENGES", "Balanced Engineering Assessment")
add_cards(s39, [
    ("Advantages", "• 100% offline privacy & zero external API cost\n• Persistent personal memory & goal tracking\n• Hybrid RAG with [filename] source citations\n• Measurable learning from user feedback\n• Full /why transparency & Compare Mode", GREEN),
    ("Disadvantages", "• Output fluency depends on 1.7B local model capacity\n• Multi-stage processing adds latency vs. single prompt\n• Offline mode cannot fetch live web data unless uploaded\n• Requires local GPU/RAM resources (e.g., 4GB VRAM)", ORANGE),
    ("Challenges Solved", "• Fitting 1.7B LLM + embeddings inside 4GB RTX 3050 VRAM\n• Enforcing feedback rules via PASS/FIX auto-retry\n• Gating Reflexion (/deep) to preserve interactive speed\n• Masking secrets before SQLite persistence", BLUE),
], top=1.45, cols=3, height=5.2, body_size=13)


# =========================================================
# 40-47. TESTING, LEARNING CURVES, BENCHMARKS & DISCUSSION
# =========================================================
s40 = new_slide("TESTING & VERIFICATION — AUTOMATED UNIT SUITE", "10/10 Unit Tests Passing in 48.810s (tests/test_cognitiveos.py)")
add_centered_picture(s40, os.path.join(ASSETS, "chart_unit_tests.png"))

s41 = new_slide("EXPERIMENTAL RESULTS — KEY METRICS DASHBOARD", "Summary of All Verified Benchmarks on Local Ollama (qwen3:1.7b)")
add_centered_picture(s41, os.path.join(ASSETS, "results_cards.png"))

s42 = new_slide("BENCHMARK 1 — LEARNING CURVE, CONFUSION MATRIX & F1", "Softmax ML Router: 95.8% Accuracy (vs. 62.5% Regex) & 0.9581 Macro-F1")
add_centered_picture(s42, os.path.join(ASSETS, "chart_learning_curve.png"))

s43 = new_slide("BENCHMARK 2 — HYBRID RAG RETRIEVAL (R@3 & MRR)", "11/12 (91.7%) Recall@3 Across BM25, Dense & Hybrid RRF (0.9167 Dense MRR)")
add_centered_picture(s43, os.path.join(ASSETS, "chart_retrieval_eval.png"))

s44 = new_slide("BENCHMARK 3 — FEEDBACK LEARNING EVALUATION (20-Q)", "Pass Rate Jumped From 15.0% (3/20) to 80.0% (16/20) After Feedback Rules")
add_centered_picture(s44, os.path.join(ASSETS, "chart_feedback_learning.png"))

s45 = new_slide("BENCHMARK 4 — PROGRESSIVE ABLATION STUDY (8-Q)", "Module-by-Module Accuracy Gain (+25%) vs. Latency Trade-Off")
add_centered_picture(s45, os.path.join(ASSETS, "chart_ablation_latency.png"))

s46 = new_slide("BENCHMARK 5 — PERSONAL RECALL & QUALITY COMPARISON", "CogniCore vs. Plain Ollama Baseline (bench_results.json & eval_results.json)")
add_table(s46,
    ["Evaluation Dimension", "Plain Ollama (qwen3:1.7b)", "CogniCore (Full System)", "Observed Advantage"],
    [
        ["Cross-Session Personal Recall (4 Qs)", "0 / 4 (0.0%)", "4 / 4 (100.0%)", "+100% personal continuity"],
        ["20-Question Overall Quality Score", "84 / 100", "89 / 100", "+5 pts higher grounded quality"],
        ["Intent Routing Accuracy (24 Qs)", "N/A (or 62.5% Regex)", "23 / 24 (95.8%, F1 0.9581)", "+33.3% over regex baseline"],
        ["Greeting / Self-Lookup Latency", "~4.8s (LLM call)", "0.0s (Fast Path, 0 LLM)", "Instant response, 0 GPU cost"],
        ["Steady-State Knowledge Q&A Latency", "4.82s – 4.92s", "5.05s – 6.13s", "~0.2s – 1.2s overhead for RAG+Memory"],
        ["Explainability & Source Grounding", "None (Black box)", "/why trace + [file] badges", "Full auditability per turn"],
    ],
    [3.3, 2.4, 2.9, 3.5], top=1.38, height=5.35, font_size=12
)

s47 = new_slide("RESULT & DISCUSSION", "Honest Scientific Assessment & Design Trade-offs")
add_bullets(s47, 0.7, 1.38, 11.9, 5.4, [
    ("Where CogniCore Excels", "Personal memory recall (4/4 vs. 0/4), intent routing (95.8% vs. 62.5% regex), Hybrid RAG grounding (0.917 R@3), and post-feedback compliance (15.0% -> 80.0%)."),
    ("Why Semantic Memory Matters Most", "In the 8-question ablation, Semantic Memory alone drove the +25.0% accuracy jump (62.5% -> 87.5%) with 7.84s average latency."),
    ("Latency vs. Depth Trade-off", "Adding Hybrid KB (10.00s), Feedback Checks (10.48s), and full Reflexion (11.98s) increases response time—so CogniCore gates /deep and retries selectively."),
    ("Remaining Limitations", "2 regressions occurred in the 20-Q feedback test when unrelated rules competed in the 3,600-char prompt; held-out test sets (24Q/20Q/12Q/8Q) can be scaled larger."),
], font_size=15.5, space_after=14)


# =========================================================
# 48. CONCLUSION & FUTURE SCOPE
# =========================================================
s48 = new_slide("CONCLUSION & FUTURE SCOPE", "Summary of Contributions and Next Evolution")
add_cards(s48, [
    ("Conclusion", "• Built CogniCore, a complete 100% offline cognitive controller for local LLMs on consumer hardware (qwen3:1.7b + SQLite).\n• Proved measurable gains in routing (95.8%), personal recall (4/4 vs 0/4), retrieval (0.917 R@3), and post-feedback compliance (15% → 80%).\n• Delivered full /why transparency, animated Brain Flow visualization, and 10/10 passing unit tests.", BLUE),
    ("Future Scope", "• Scale router, retrieval, and ablation benchmarks to 100+ held-out queries.\n• Add local multimodal support (voice/speech-to-text & image OCR).\n• Introduce interactive memory-graph editing so users can visually inspect and prune consolidated insights.\n• Support pluggable larger local models (e.g., 7B/8B) on higher-VRAM GPUs.", GREEN),
], top=1.45, cols=2, height=5.1, body_size=14)


# =========================================================
# 49. REFERENCES
# =========================================================
s49 = new_slide("REFERENCES", "Key Peer-Reviewed & Foundational Research Cited")
refs = [
    "[1] Vaswani, A., et al. (2017). Attention Is All You Need. NeurIPS 2017.",
    "[2] Lewis, P., et al. (2020). Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks. NeurIPS 2020.",
    "[3] Robertson, S., & Zaragoza, H. (2009). The Probabilistic Relevance Framework: BM25 and Beyond. FnTIR, 3(4).",
    "[4] Cormack, G. V., Clarke, C. L., & Buettcher, S. (2009). Reciprocal Rank Fusion outperforms Condorcet. SIGIR 2009.",
    "[5] Park, J. S., et al. (2023). Generative Agents: Interactive Simulacra of Human Behavior. ACM UIST 2023.",
    "[6] Packer, C., et al. (2023). MemGPT: Towards LLMs as Operating Systems. COLM / arXiv:2310.08560.",
    "[7] Shinn, N., et al. (2023). Reflexion: Language Agents with Verbal Reinforcement Learning. NeurIPS 2023.",
    "[8] Yao, S., et al. (2023). ReAct: Synergizing Reasoning and Acting in Language Models. ICLR 2023.",
    "[9] Asai, A., et al. (2024). Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection. ICLR 2024.",
    "[10] Nussbaum, Z., et al. (2024). Nomic Embed: Training a Reproducible Long Context Text Embedder. TMLR / arXiv:2402.01613.",
    "[11] Ong, I., et al. (2024). RouteLLM: Learning to Route LLMs with Preference Data. arXiv:2406.18665.",
    "[12] Chhikara, P., et al. (2025). Mem0: Building Production-Ready AI Agents with Scalable Long-Term Memory. arXiv:2504.19413.",
    "[13] Webb, T., Mondal, S. S., & Momennejad, I. (2025). A Brain-Inspired Agentic Architecture to Improve Planning. Nature Communications.",
    "[14] Li, B., & Zhao, C. (2025). Self-Reflection Enhances LLMs Towards Substantial Academic Response. npj Artificial Intelligence.",
    "[15] Muthusami, R., & Saritha, K. (2026). Hybrid Retrieval Generation for Structured Reasoning with LLMs. Discover AI.",
    "[16] Kirubavathi, G., Gopi, M., & Vidhun, K. S. (2026). VG-RAG: Verification-Gated RAG. Scientific Reports.",
]
tb = s49.shapes.add_textbox(Inches(0.65), Inches(1.28), Inches(12.0), Inches(5.7))
tf = tb.text_frame
tf.word_wrap = True
for j, ref in enumerate(refs):
    p = tf.paragraphs[0] if j == 0 else tf.add_paragraph()
    p.space_after = Pt(3.5)
    r = p.add_run()
    r.text = ref
    r.font.name = "Segoe UI"
    r.font.size = Pt(11.2)
    r.font.color.rgb = DARK_TEXT


# =========================================================
# 50. THANK YOU
# =========================================================
s50 = new_slide(footer=False)
s50.shapes.add_picture(os.path.join(ASSETS, "thank_you.png"), Inches(0), Inches(0), width=Inches(13.333), height=Inches(7.5))

prs.save(OUT_PPT)
print(f"Saved {OUT_PPT} with {len(prs.slides)} slides.")
