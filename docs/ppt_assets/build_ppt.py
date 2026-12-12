import os
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE
from PIL import Image

OUT_PPT = r"C:\Users\dudea\cognitiveOS\CogniCore_B14.pptx"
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
        # Top accent bar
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
        r.font.size = Pt(24)
        r.font.bold = True
        r.font.color.rgb = NAVY

        # Thin divider line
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
        fr.text = "CogniCore  |  Dept. of AIML, NMREC  |  Batch B14"
        fr.font.name = "Segoe UI"
        fr.font.size = Pt(10)
        fr.font.color.rgb = MUTED

        pg = s.shapes.add_textbox(Inches(11.8), Inches(7.1), Inches(0.95), Inches(0.3))
        pp = pg.text_frame.paragraphs[0]
        pp.alignment = PP_ALIGN.RIGHT
        pr = pp.add_run()
        pr.text = str(slide_num)
        pr.font.name = "Segoe UI"
        pr.font.size = Pt(10)
        pr.font.bold = True
        pr.font.color.rgb = NAVY
    return s


def add_bullets(slide, left, top, width, height, items, font_size=16, space_after=10):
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


def add_cards(slide, cards, top=1.35, cols=2, height=5.4, gap=0.3):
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
        p1.space_after = Pt(6)
        r1 = p1.add_run()
        r1.text = heading
        r1.font.name = "Segoe UI"
        r1.font.size = Pt(16)
        r1.font.bold = True
        r1.font.color.rgb = accent

        p2 = tf.add_paragraph()
        r2 = p2.add_run()
        r2.text = body
        r2.font.name = "Segoe UI"
        r2.font.size = Pt(13.5)
        r2.font.color.rgb = DARK_TEXT


def add_table(slide, headers, rows, col_widths, top=1.25, height=5.5, font_size=11.5):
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


# =========================================================
# SLIDE 1: TITLE SLIDE (NMREC Official Format)
# =========================================================
s1 = new_slide(footer=False)
logo_path = os.path.join(ASSETS, "college_logo.jpg")
if os.path.exists(logo_path):
    s1.shapes.add_picture(logo_path, Inches(0.75), Inches(0.32), width=Inches(1.05))

tb1 = s1.shapes.add_textbox(Inches(1.95), Inches(0.38), Inches(10.7), Inches(1.1))
tf1 = tb1.text_frame
tf1.word_wrap = True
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
tf2 = tb2.text_frame
p = tf2.paragraphs[0]
p.alignment = PP_ALIGN.CENTER
r = p.add_run()
r.text = "Divya Nagar, Ghatkesar, Medchal Dist.\nDepartment of Artificial Intelligence & Machine Learning (AIML)"
r.font.name = "Times New Roman"
r.font.size = Pt(17)
r.font.color.rgb = DARK_TEXT

# Project Title Box
title_box = s1.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.9), Inches(2.55), Inches(11.5), Inches(1.45))
title_box.fill.solid()
title_box.fill.fore_color.rgb = ROW_ALT
title_box.line.color.rgb = BRIGHT_BLUE
title_box.line.width = Pt(2)

tb3 = s1.shapes.add_textbox(Inches(1.1), Inches(2.7), Inches(11.1), Inches(1.2))
tf3 = tb3.text_frame
tf3.word_wrap = True
p = tf3.paragraphs[0]
p.alignment = PP_ALIGN.CENTER
r = p.add_run()
r.text = "CogniCore: A Local, Self-Improving\nPersonal Cognitive AI Assistant"
r.font.name = "Times New Roman"
r.font.size = Pt(28)
r.font.bold = True
r.font.color.rgb = BLUE

# Presented by (Left)
tb4 = s1.shapes.add_textbox(Inches(0.9), Inches(4.55), Inches(5.6), Inches(2.2))
tf4 = tb4.text_frame
tf4.word_wrap = True
for idx, line in enumerate([
    "Presented by Batch B14",
    "[Student 1 Name]   —   [Roll Number]",
    "[Student 2 Name]   —   [Roll Number]",
    "[Student 3 Name]   —   [Roll Number]",
    "[Student 4 Name]   —   [Roll Number]",
]):
    p = tf4.paragraphs[0] if idx == 0 else tf4.add_paragraph()
    p.space_after = Pt(4)
    r = p.add_run()
    r.text = line
    r.font.name = "Times New Roman"
    r.font.size = Pt(17 if idx == 0 else 15)
    r.font.bold = (idx == 0)
    r.font.color.rgb = NAVY if idx == 0 else DARK_TEXT

# Guide (Right)
tb5 = s1.shapes.add_textbox(Inches(8.3), Inches(5.15), Inches(4.2), Inches(1.4))
tf5 = tb5.text_frame
tf5.word_wrap = True
for idx, line in enumerate(["Under the Guidance of", "[Guide / Supervisor Name]", "[Designation], Dept. of AIML"]):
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
# SLIDE 2: OUTLINE
# =========================================================
s2 = new_slide("OUTLINE", "Presentation Roadmap — CogniCore (Batch B14)")
outline_left = [
    "1. Abstract",
    "2. Introduction",
    "3. Motivation",
    "4. Problem Identification",
    "5. Project Objectives",
    "6. Research Gap",
    "7. Literature Survey (14 Papers)",
    "8. Existing Design & Limitations",
]
outline_right = [
    "9. Proposed System & Challenges",
    "10. Core Methods (Routing, Hybrid RAG, Learning)",
    "11. System Architecture & Brain Flow",
    "12. Implementation & Web UI",
    "13. Component Deep-Dive",
    "14. Technology Stack & Design Innovations",
    "15. Result, Discussion & Conclusion",
    "16. References",
]
add_cards(s2, [
    ("Part I — Context & Literature", "\n".join(outline_left), BLUE),
    ("Part II — Architecture, Build & Evaluation", "\n".join(outline_right), GREEN),
], top=1.45, cols=2, height=5.1)


# =========================================================
# SLIDE 3: ABSTRACT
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
    "Cloud-hosted Large Language Models (LLMs) excel at general reasoning but operate as stateless, internet-dependent "
    "black boxes that forget user context after every session and cannot adapt to explicit user corrections without "
    "expensive retraining. CogniCore is a 100% local, privacy-preserving personal cognitive AI assistant "
    "powered by Ollama (qwen3:1.7b and nomic-embed-text) and a custom SQLite memory engine. It unifies four cognitive "
    "subsystems: (1) a trained Softmax ML intent router achieving 95.8% routing accuracy with a 0.0s fast path for greetings "
    "and personal recall; (2) a Hippocampus memory store using compact float32 binary BLOBs, semantic deduplication, and "
    "usage-weighted consolidation; (3) a Neocortex Hybrid RAG pipeline combining sparse BM25 and dense cosine search via "
    "Reciprocal Rank Fusion (0.917 Recall@3) over local .txt, .md, and .pdf files; and (4) a Feedback-Rule Learning & "
    "Reflexion loop that boosts task pass rates from 15.0% to 80.0% across 20 evaluation queries while exposing every "
    "decision transparently via /why."
)
r.font.name = "Segoe UI"
r.font.size = Pt(16.5)
r.font.color.rgb = DARK_TEXT

kw = s3.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.6), Inches(5.65), Inches(12.1), Inches(1.0))
kw.fill.solid()
kw.fill.fore_color.rgb = ROW_ALT
kw.line.color.rgb = BLUE
ktb = s3.shapes.add_textbox(Inches(0.85), Inches(5.82), Inches(11.6), Inches(0.7))
ktf = ktb.text_frame
ktf.word_wrap = True
kp = ktf.paragraphs[0]
kr1 = kp.add_run()
kr1.text = "Keywords: "
kr1.font.name = "Segoe UI"
kr1.font.size = Pt(15)
kr1.font.bold = True
kr1.font.color.rgb = NAVY
kr2 = kp.add_run()
kr2.text = "CogniCore, Local LLM, Ollama, Softmax Intent Routing, Hybrid RAG, Reciprocal Rank Fusion, Feedback-Rule Learning, Reflexion, Explainable AI (/why)"
kr2.font.name = "Segoe UI"
kr2.font.size = Pt(15)
kr2.font.color.rgb = DARK_TEXT


# =========================================================
# SLIDE 4: INTRODUCTION
# =========================================================
s4 = new_slide("INTRODUCTION", "Moving from Stateless Cloud Chatbots to Personal Local Cognitive Systems")
add_bullets(s4, 0.7, 1.4, 11.9, 5.3, [
    ("Shift in AI Paradigm", "Modern AI assistants are moving from single-turn prompt-response generators to persistent agents with memory, retrieval, and self-reflection."),
    ("Privacy & Offline Ownership", "Personal goals, study notes, and private conversations should remain on the user's own laptop rather than external cloud servers."),
    ("CogniCore Vision", "A modular, brain-inspired personal AI running fully offline on consumer hardware (Windows 11, Ollama qwen3:1.7b + nomic-embed-text)."),
    ("Zero-Framework Engineering", "Built cleanly in Python 3.13 + SQLite without heavy abstractions like LangChain or ChromaDB—every vector, rank, and route is inspectable."),
    ("Explainable by Design", "Every response surfaces the exact memories, [filename] citations, feedback rules, and router confidence used via inline /why badges."),
], font_size=17, space_after=16)


# =========================================================
# SLIDE 5: MOTIVATION
# =========================================================
s5 = new_slide("MOTIVATION", "Why Personal AI Must Be Local, Persistent, and Self-Improving")
add_cards(s5, [
    ("1. Cloud Privacy & Cost", "Sending personal notes, API keys, and daily goals to cloud APIs raises privacy risks and recurring subscription costs.", BLUE),
    ("2. Session Amnesia", "Plain local LLMs (e.g., raw Ollama) score 0/4 on cross-session personal recall—every chat starts from zero.", RED),
    ("3. No Feedback Adaptation", "Saying 'that answer was wrong' in standard chat does not enforce behavioral corrections on future similar questions.", GREEN),
    ("4. Black-Box Opacity", "Users cannot verify whether an answer came from their own PDFs, a remembered preference, or model hallucination.", RGBColor(0x7C, 0x3A, 0xED)),
], top=1.45, cols=2, height=5.2)


# =========================================================
# SLIDE 6: PROBLEM IDENTIFICATION
# =========================================================
s6 = new_slide("PROBLEM IDENTIFICATION", "Core Technical Bottlenecks in Lightweight Personal AI")
add_cards(s6, [
    ("P1. Brittle Intent Routing", "Rule/regex routers fail on paraphrased queries (only 62.5% accuracy), either wasting LLM calls on greetings or skipping retrieval.", BLUE),
    ("P2. Single-Mode Retrieval Failure", "Pure keyword search misses paraphrases; pure dense search misses exact formulas/terms like F = ma or Python dict syntax.", GREEN),
    ("P3. Passive Memory Without Learning", "Simply storing raw chat logs in SQLite fails to enforce user corrections or distill durable behavioral insights over time.", RED),
    ("P4. Latency vs. Depth on Edge GPUs", "Running multi-step LLM chains sequentially on 4GB VRAM laptops causes multi-second stalls unless gated intelligently.", RGBColor(0xEA, 0x58, 0x0C)),
], top=1.45, cols=2, height=5.2)


# =========================================================
# SLIDE 7: PROJECT OBJECTIVES
# =========================================================
s7 = new_slide("PROJECT OBJECTIVES", "Measurable Engineering & Research Goals")
add_bullets(s7, 0.7, 1.4, 11.9, 5.3, [
    ("Objective 1 — 100% Offline Execution", "Run full inference and embeddings locally via Ollama (qwen3:1.7b + nomic-embed-text) with zero internet dependency."),
    ("Objective 2 — Learned Semantic Routing", "Replace brittle regex routing with a trained Softmax ML classifier over 768-d embeddings plus a 0.0s fast path for greetings/lookups."),
    ("Objective 3 — Hybrid Grounded Knowledge", "Implement Sparse BM25 + Dense vector search fused via Reciprocal Rank Fusion (RRF) over .txt, .md, and .pdf files with [file] citations."),
    ("Objective 4 — Provable Feedback Learning", "Convert negative user feedback into high-priority Mandatory Feedback Rules with PASS/FIX compliance verification and periodic Insight consolidation."),
    ("Objective 5 — Full Transparency & Evaluation", "Provide /why explainability, side-by-side Plain Ollama comparison, and quantitative benchmarks (Router, Retrieval, Feedback, Ablation)."),
], font_size=16.5, space_after=15)


# =========================================================
# SLIDE 8: RESEARCH GAP
# =========================================================
s8 = new_slide("RESEARCH GAP", "Comparing Existing Paradigms Against CogniCore")
add_table(s8,
    ["System / Paradigm", "Offline & Private", "Persistent Memory", "Hybrid RAG", "Feedback Rule Learning", "/why Transparency"],
    [
        ["Cloud Chatbots (ChatGPT / Gemini)", "No (Cloud)", "Partial", "Cloud-only", "No strict rules", "Black box"],
        ["Plain Local LLM (Ollama CLI)", "Yes (100%)", "No (0/4)", "No", "No", "No"],
        ["Standard RAG Pipelines", "Optional", "No user state", "Often dense-only", "No", "Partial"],
        ["Heavy Agent Frameworks (LangChain)", "Complex setup", "External Vector DB", "Plugin-dependent", "No built-in loop", "Trace logs only"],
        ["CogniCore (Proposed)", "Yes (100%)", "SQLite BLOBs + Insights", "BM25 + Dense RRF", "Mandatory Rules + Retry", "Inline /why + Compare"],
    ],
    [3.1, 1.6, 2.0, 1.8, 1.9, 1.7],
    top=1.4, height=4.9, font_size=12.5
)


# =========================================================
# SLIDE 9: LITERATURE SURVEY DIVIDER
# =========================================================
s9 = new_slide(footer=True)
bg = s9.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.0))
bg.fill.solid()
bg.fill.fore_color.rgb = NAVY
bg.line.fill.background()
tb = s9.shapes.add_textbox(Inches(1.0), Inches(2.5), Inches(11.3), Inches(2.0))
p = tb.text_frame.paragraphs[0]
p.alignment = PP_ALIGN.CENTER
r = p.add_run()
r.text = "LITERATURE SURVEY"
r.font.name = "Times New Roman"
r.font.size = Pt(46)
r.font.bold = True
r.font.color.rgb = BRIGHT_BLUE
p2 = tb.text_frame.add_paragraph()
p2.alignment = PP_ALIGN.CENTER
r2 = p2.add_run()
r2.text = "14 Peer-Reviewed & Foundational Works Across Agent Memory, Self-Reflection, Hybrid RAG & Routing"
r2.font.name = "Segoe UI"
r2.font.size = Pt(18)
r2.font.color.rgb = WHITE


# =========================================================
# SLIDES 10-13: LITERATURE SURVEY TABLES
# =========================================================
lit_cols = [0.65, 2.2, 3.1, 4.15, 2.0]
lit_hdrs = ["S.No", "Author(s) & Year", "Title", "Key Contribution", "Publication"]

add_table(new_slide("LITERATURE SURVEY (1/4) — Cognitive Memory & Agents"), lit_hdrs, [
    ["1", "Park et al. (2023)", "Generative Agents: Interactive Simulacra of Human Behavior", "Introduced memory stream, periodic reflection into insights, and planning.", "ACM UIST 2023"],
    ["2", "Packer et al. (2023)", "MemGPT: Towards LLMs as Operating Systems", "OS-inspired virtual context management paging between working & external memory.", "arXiv:2310.08560"],
    ["3", "Chhikara et al. (2025)", "Mem0: Building Production-Ready AI Agents with Scalable Long-Term Memory", "Dynamic extraction, consolidation & retrieval cutting latency and token overhead.", "arXiv:2504.19413"],
], lit_cols, top=1.35, height=5.2, font_size=12)

add_table(new_slide("LITERATURE SURVEY (2/4) — Self-Reflection & Reasoning"), lit_hdrs, [
    ["4", "Shinn et al. (2023)", "Reflexion: Language Agents with Verbal Reinforcement Learning", "Verbal self-critique stored in episodic memory to fix errors without weight updates.", "arXiv:2303.11366"],
    ["5", "Yao et al. (2023)", "ReAct: Synergizing Reasoning and Acting in Language Models", "Interleaves reasoning traces with grounded retrieval/tool actions to curb hallucination.", "arXiv:2210.03629"],
    ["6", "Asai et al. (2023)", "Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection", "Adaptive retrieval gating and self-critique tokens for factual grounding.", "arXiv:2310.11511"],
], lit_cols, top=1.35, height=5.2, font_size=12)

add_table(new_slide("LITERATURE SURVEY (3/4) — Retrieval, Fusion & Embeddings"), lit_hdrs, [
    ["7", "Lewis et al. (2020)", "Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks", "Combined parametric LLM memory with non-parametric dense retrieval.", "NeurIPS 2020"],
    ["8", "Robertson & Zaragoza (2009)", "The Probabilistic Relevance Framework: BM25 and Beyond", "Gold-standard sparse lexical ranking with term saturation and length normalization.", "FnTIR 2009"],
    ["9", "Cormack et al. (2009)", "Reciprocal Rank Fusion outperforms Condorcet and individual Rank Learning", "Scale-free rank fusion (1/(k+r)) combining sparse and dense retrievers.", "ACM SIGIR 2009"],
    ["10", "Nussbaum et al. (2024)", "Nomic Embed: Training a Reproducible Long Context Text Embedder", "Open-weights 768-d 8192-token embedder ideal for local Ollama deployment.", "arXiv:2402.01613 (TMLR)"],
], lit_cols, top=1.35, height=5.4, font_size=11.5)

add_table(new_slide("LITERATURE SURVEY (4/4) — Semantic Routing & Evolving Memory"), lit_hdrs, [
    ["11", "Ong et al. (2024)", "RouteLLM: Learning to Route LLMs with Preference Data", "Learned query routing to optimize quality vs. inference cost.", "arXiv:2406.18665"],
    ["12", "Xu et al. (2025)", "A-MEM: Agentic Memory for LLM Agents", "Zettelkasten-inspired dynamic note linking and memory evolution.", "arXiv:2502.12110"],
    ["13", "Rasmussen et al. (2025)", "Zep: A Temporal Knowledge Graph Architecture for Agent Memory", "Episodic + semantic hierarchical memory subgraphs for cross-session recall.", "arXiv:2501.13956"],
    ["14", "Reimers & Gurevych (2019)", "Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks", "Bi-encoder paradigm enabling fast cosine-similarity semantic retrieval.", "EMNLP 2019"],
], lit_cols, top=1.35, height=5.4, font_size=11.5)


# =========================================================
# SLIDE 14: EXISTING DESIGN
# =========================================================
s14 = new_slide("EXISTING DESIGN", "Limitations of Standard Local & Cloud LLM Workflows")
add_bullets(s14, 0.7, 1.4, 11.9, 5.2, [
    ("Stateless Single-Pass Prompting", "User query goes directly to the LLM; once the session closes, name, goals, preferences, and corrections vanish."),
    ("Unfiltered Execution Overhead", "Every input—even 'hi' or 'what is my name?'—triggers full LLM generation, wasting GPU cycles and latency."),
    ("Keyword-Only or Heavy-Stack Retrieval", "Simple apps use SQL LIKE (missing semantics), while enterprise stacks require external Docker/ChromaDB/LangChain dependencies."),
    ("No Closed-Loop Correction", "User thumbs-down feedback is either ignored or logged passively without enforcing behavior changes on subsequent turns."),
], font_size=17, space_after=16)


def add_centered_picture(slide, img_path, top=1.38, max_w=12.1, max_h=5.55):
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = min(max_w / iw, max_h / ih)
    w = iw * ratio
    h = ih * ratio
    left = (13.333 - w) / 2.0
    slide.shapes.add_picture(img_path, Inches(left), Inches(top), width=Inches(w), height=Inches(h))


# =========================================================
# SLIDE 15: PROPOSED SYSTEM
# =========================================================
s15 = new_slide("PROPOSED SYSTEM", "5-Layer CogniCore Architecture (100% Local Python + SQLite + Ollama)")
add_centered_picture(s15, os.path.join(ASSETS, "proposed_architecture.png"))


# =========================================================
# SLIDE 16: CHALLENGES AND ISSUES
# =========================================================
s16 = new_slide("CHALLENGES AND ISSUES", "Engineering Constraints Solved During Implementation")
add_cards(s16, [
    ("1. 4GB VRAM & CPU/GPU Contention", "Laptop RTX 3050 (4GB) shares VRAM with OS/browser; switching from qwen3:4b to qwen3:1.7b + single-call synthesis stabilized latency.", BLUE),
    ("2. Small-Model Rule Adherence", "1.7B models occasionally ignore prompt instructions; solved via a 3,600-char token budget prioritizing rules + PASS/FIX compliance auto-retry.", GREEN),
    ("3. Latency of Full Reflexion", "Running Reflexion on every query raised latency to 11.98s; gated /deep and compliance checks selectively to keep normal chats fast.", RGBColor(0xEA, 0x58, 0x0C)),
    ("4. Sensitive Data in Persistent Memory", "Users may paste API keys or passwords; added zero-LLM regex secret redaction (cos/redact.py) before SQLite storage.", RED),
], top=1.45, cols=2, height=5.2)


# =========================================================
# SLIDES 17-19: METHODS 1, 2, 3
# =========================================================
s17 = new_slide("METHOD - 1: SEMANTIC INTENT ROUTING", "Trained Softmax Classifier over 768-d nomic-embed-text Embeddings")
add_centered_picture(s17, os.path.join(ASSETS, "method1_routing.png"))

s18 = new_slide("METHOD - 2: HYBRID RAG RETRIEVAL", "Sparse BM25 + Dense Cosine Embeddings Fused with Reciprocal Rank Fusion")
add_centered_picture(s18, os.path.join(ASSETS, "method2_hybrid_rag.png"))

s19 = new_slide("METHOD - 3: FEEDBACK-RULE LEARNING & CONSOLIDATION", "From Passive Storage to Measurable Post-Feedback Improvement")
add_centered_picture(s19, os.path.join(ASSETS, "method3_learning_reflexion.png"))


# =========================================================
# SLIDES 20-22: SYSTEM ARCHITECTURE & BRAIN FLOW
# =========================================================
s20 = new_slide("SYSTEM ARCHITECTURE OVERVIEW", "End-to-End Request Lifecycle in CogniCore")
add_centered_picture(s20, os.path.join(DOCS, "architecture_workflow.png"))

s21 = new_slide("COGNITIVE BRAIN WORKFLOW", "Brain-Inspired Mapping: Hippocampus, Neocortex, Brain Synthesis & Metacognition")
add_centered_picture(s21, os.path.join(DOCS, "cognitive_brain_workflow.png"))

s22 = new_slide("SYSTEM ARCHITECTURE — STAGE BREAKDOWN", "7 Coordinated Stages from User Input to Consolidation")
add_bullets(s22, 0.7, 1.38, 11.9, 5.4, [
    ("1. Passive Learner (cos/learning.py)", "Extracts user name, goals, style preferences, and personal facts with 0 LLM calls; redacts secrets via cos/redact.py."),
    ("2. Semantic Intent Router (cos/controller.py)", "Classifies query into greeting, chat, answer, or plan using SoftmaxClassifier (95.8% acc) with regex fallback."),
    ("3. Fast-Path or Parallel Context Retrieval", "Greetings & self-questions return in 0.0s; other queries fetch SQLite Hippocampus memories + Neocortex Hybrid RAG chunks."),
    ("4. Token-Budgeted Brain Synthesis (cos/brain.py)", "Builds a 3,600-char prompt prioritizing Mandatory Feedback Rules, insights, profile, and [filename] citations for qwen3:1.7b."),
    ("5. Metacognition & Compliance Gate (cos/engine.py)", "Verifies drafts against active feedback rules (PASS/FIX auto-retry) and runs /deep Reflexion critique when requested."),
    ("6. Streaming Output & /why Explainability", "Streams SSE tokens + live pipeline stage indicators, clickable source badges, and side-by-side Compare Mode."),
    ("7. Feedback & Insight Consolidation", "👍 boosts episode importance (0.9); 👎 stores a mandatory rule (0.95); every 6 episodes qwen3:1.7b distills durable insights."),
], font_size=14.5, space_after=10)


# =========================================================
# SLIDE 23: IMPLEMENTATION SCREENSHOT
# =========================================================
s23 = new_slide("IMPLEMENTATION — LOCAL WEB UI & BRAIN FLOW", "Live SSE Streaming, 6-Stage Pipeline Bar, Compare Mode & /why Context Badges")
add_centered_picture(s23, os.path.join(DOCS, "webui_preview.png"))


# =========================================================
# SLIDES 24-25: COMPONENT DEEP-DIVE
# =========================================================
s24 = new_slide("COMPONENT DEEP-DIVE (1/2)", "Control, Memory & Knowledge Subsystems")
add_cards(s24, [
    ("cos/classifier.py & cos/controller.py", "• Pure-Python Multinomial Logistic Regression (L2 reg, 68 train samples)\n• Persists weights to data/intent_model.json\n• 0.0s fast-path bypass for greetings", BLUE),
    ("cos/memory.py & cos/redact.py", "• SQLite binary float32 BLOBs (struct.pack) for 768-d vectors\n• Composite score: cosine × importance × recency × usage\n• Semantic deduplication, decay_unused(), & secret masking", GREEN),
    ("cos/knowledge.py (Hybrid RAG)", "• Custom BM25 + Dense nomic-embed-text fused via RRF\n• Ingests .txt, .md, and .pdf (pypdf) with [filename] tags\n• Persistent data/kb_cache.json avoids re-embedding", RGBColor(0x7C, 0x3A, 0xED)),
    ("data/cognitiveos.db (Persistence)", "• Unified storage for memories, user_profile, sessions & chat_messages\n• Episode pruning (max_episodes=200)\n• Full JSON export/import backup support", RGBColor(0xEA, 0x58, 0x0C)),
], top=1.42, cols=2, height=5.3)

s25 = new_slide("COMPONENT DEEP-DIVE (2/2)", "Synthesis, Learning & Interactive Interfaces")
add_cards(s25, [
    ("cos/brain.py (Synthesis Engine)", "• Enforces MAX_SYSTEM_CHARS = 3600 budget\n• Places Mandatory Feedback Rules at highest prompt priority\n• Streams responses from local Ollama qwen3:1.7b", BLUE),
    ("cos/learning.py (Adaptive Loop)", "• Passive regex extraction of name, goals, and style\n• Explicit Remember that... / Forget... commands\n• Stores 👎 corrections as 0.95-importance rules", GREEN),
    ("cos/engine.py (CogniCore Core)", "• Orchestrates 7-stage pipeline + plain_ask() baseline\n• Runs PASS/FIX rule compliance retry & /deep Reflexion\n• Triggers Generative-Agents consolidation every 6 episodes", RGBColor(0x7C, 0x3A, 0xED)),
    ("web.py & main.py (UI / CLI)", "• ThreadingHTTPServer with SSE token & stage streaming\n• Multi-session chat switcher, PDF upload, Compare Mode\n• Animated 4-column Brain Flow visualizer & /why drawer", RGBColor(0xEA, 0x58, 0x0C)),
], top=1.42, cols=2, height=5.3)


# =========================================================
# SLIDE 26: TECHNOLOGY STACK (REAL STACK ONLY)
# =========================================================
s26 = new_slide("TECHNOLOGY STACK", "100% Custom, Zero-Framework Implementation (No LangChain or ChromaDB)")
add_table(s26,
    ["Category", "Technology / Mechanism", "Purpose in CogniCore"],
    [
        ["Language & Runtime", "Python 3.13 (venv)", "Core modular engine, ML math, HTTP server & automated test suite"],
        ["Local LLM & Embeddings", "Ollama (qwen3:1.7b & nomic-embed-text)", "Offline text synthesis (1.7B) and 768-d semantic embeddings"],
        ["Intent Classification", "Custom SoftmaxClassifier (Pure Python)", "Multinomial Logistic Regression routing queries in 4 classes"],
        ["Memory Storage", "SQLite3 + struct.pack float32 BLOBs", "Compact persistent storage for facts, insights, rules, episodes & chats"],
        ["Knowledge Retrieval", "Custom BM25 + Dense RRF + pypdf", "Hybrid lexical + semantic RAG over .txt, .md, and .pdf files"],
        ["Web Server & Frontend", "ThreadingHTTPServer + Vanilla HTML/CSS/JS + SSE", "Real-time streaming UI, Brain Flow visualizer & Compare Mode"],
        ["Privacy & Testing", "cos/redact.py + unittest (10 tests)", "Zero-LLM secret masking and automated end-to-end verification"],
    ],
    [2.5, 4.1, 5.5], top=1.35, height=5.4, font_size=12
)


# =========================================================
# SLIDE 27: DESIGN INNOVATIONS & UNIQUE FEATURES
# =========================================================
s27 = new_slide("DESIGN INNOVATIONS & THOUGHTFUL DECISIONS", "What Makes CogniCore Stand Out")
add_cards(s27, [
    ("0.0s Fast-Path Bypass", "Greetings and direct personal memory lookups resolve directly from SQLite in 0.0s with 0 LLM calls.", BLUE),
    ("Mandatory Feedback Rules + Retry", "Negative feedback writes a 0.95-priority rule checked by a PASS/FIX gate that auto-rewrites non-compliant drafts.", GREEN),
    ("Vector Search Without Vector DBs", "768-d vectors stored as compact binary BLOBs inside a single SQLite file—zero Docker or ChromaDB overhead.", RGBColor(0x7C, 0x3A, 0xED)),
    ("Built-in /why & Compare Mode", "Users inspect exact retrieved facts, [file] citations, and rules, and compare CogniCore vs. Plain Ollama side-by-side.", RGBColor(0xEA, 0x58, 0x0C)),
], top=1.45, cols=2, height=5.2)


# =========================================================
# SLIDE 28: RESULT — METRIC CARDS
# =========================================================
s28 = new_slide("RESULT — KEY EXPERIMENTAL METRICS", "Quantitative Evaluation Across Routing, Retrieval, Feedback & Recall")
add_centered_picture(s28, os.path.join(ASSETS, "results_cards.png"))


# =========================================================
# SLIDE 29: RESULT — CHARTS
# =========================================================
s29 = new_slide("RESULT — BENCHMARK & ABLATION CHARTS", "Module-by-Module Contribution and Accuracy vs. Latency Trade-offs")
add_centered_picture(s29, os.path.join(ASSETS, "results_charts.png"))


# =========================================================
# SLIDE 30: RESULT & DISCUSSION
# =========================================================
s30 = new_slide("RESULT & DISCUSSION", "Verified Findings, Honest Trade-offs & System Reliability")
add_bullets(s30, 0.7, 1.38, 11.9, 5.4, [
    ("Intent Routing Breakthrough", "Trained Softmax ML router improved accuracy from 15/24 (62.5%, Macro-F1 0.5701) to 23/24 (95.8%, Macro-F1 0.9581), with 1.00 F1 on plan and answer."),
    ("Feedback Learning Proven (20-Q Eval)", "In a fresh session, pass rate rose from 3/20 (15.0%) before feedback to 16/20 (80.0%) after feedback—fixing 15/17 (88.2%) missed cases (13 auto-retried, 2 regressions)."),
    ("Hybrid RAG Grounding (12-Q Eval)", "BM25, Dense, and Hybrid RRF each achieved 11/12 (91.7%) Recall@3, with Dense reaching 0.9167 MRR and Hybrid RRF combining lexical + semantic coverage."),
    ("Ablation Trade-off (8-Q Eval)", "Semantic Memory drove the +25% jump (62.5% -> 87.5%; 4.43s -> 7.84s). Adding Knowledge, Rules & Reflexion preserved 87.5% while increasing latency to 11.98s."),
    ("Personal Recall & Reliability", "CogniCore scored 4/4 on cross-session personal recall (vs. 0/4 Plain Ollama), 89/100 vs. 84/100 quality on 20-Q eval, and 10/10 passing unit tests."),
], font_size=15.5, space_after=13)


# =========================================================
# SLIDE 31: CONCLUSION & FUTURE SCOPE
# =========================================================
s31 = new_slide("CONCLUSION & FUTURE SCOPE", "Summary of Contributions and Next Evolution")
add_cards(s31, [
    ("Conclusion", "• Built a complete, 100% offline personal cognitive AI on consumer hardware (qwen3:1.7b + SQLite).\n• Proved measurable gains in routing (95.8%), personal recall (4/4 vs 0/4), retrieval (0.917 R@3), and post-feedback compliance (15% → 80%).\n• Delivered full /why transparency, Brain Flow visualization, and side-by-side baseline comparison.", BLUE),
    ("Future Scope", "• Expand router & ablation benchmarks to 100+ held-out queries.\n• Add local multimodal support (voice/speech-to-text & image OCR).\n• Introduce interactive memory-graph editing so users can visually inspect and prune consolidated insights.\n• Support pluggable larger local models (e.g., 7B/8B) on higher-VRAM GPUs.", GREEN),
], top=1.45, cols=2, height=5.1)


# =========================================================
# SLIDE 32: REFERENCES
# =========================================================
s32 = new_slide("REFERENCES", "Peer-Reviewed & Foundational Research Cited")
refs = [
    "[1] Park, J. S., et al. (2023). Generative Agents: Interactive Simulacra of Human Behavior. ACM UIST 2023.",
    "[2] Packer, C., et al. (2023). MemGPT: Towards LLMs as Operating Systems. arXiv:2310.08560.",
    "[3] Shinn, N., et al. (2023). Reflexion: Language Agents with Verbal Reinforcement Learning. arXiv:2303.11366.",
    "[4] Lewis, P., et al. (2020). Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks. NeurIPS 2020.",
    "[5] Robertson, S., & Zaragoza, H. (2009). The Probabilistic Relevance Framework: BM25 and Beyond. FnTIR, 3(4).",
    "[6] Cormack, G. V., Clarke, C. L., & Buettcher, S. (2009). Reciprocal Rank Fusion outperforms Condorcet. SIGIR 2009.",
    "[7] Yao, S., et al. (2023). ReAct: Synergizing Reasoning and Acting in Language Models. arXiv:2210.03629.",
    "[8] Asai, A., et al. (2023). Self-RAG: Learning to Retrieve, Generate, and Critique through Self-Reflection. arXiv:2310.11511.",
    "[9] Nussbaum, Z., et al. (2024). Nomic Embed: Training a Reproducible Long Context Text Embedder. arXiv:2402.01613 (TMLR).",
    "[10] Ong, I., et al. (2024). RouteLLM: Learning to Route LLMs with Preference Data. arXiv:2406.18665.",
    "[11] Chhikara, P., et al. (2025). Mem0: Building Production-Ready AI Agents with Scalable Long-Term Memory. arXiv:2504.19413.",
    "[12] Xu, W., et al. (2025). A-MEM: Agentic Memory for LLM Agents. arXiv:2502.12110.",
    "[13] Rasmussen, P., et al. (2025). Zep: A Temporal Knowledge Graph Architecture for Agent Memory. arXiv:2501.13956.",
    "[14] Reimers, N., & Gurevych, I. (2019). Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks. EMNLP 2019.",
]
tb = s32.shapes.add_textbox(Inches(0.65), Inches(1.25), Inches(12.0), Inches(5.75))
tf = tb.text_frame
tf.word_wrap = True
for idx, ref in enumerate(refs):
    p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
    p.space_after = Pt(4)
    r = p.add_run()
    r.text = ref
    r.font.name = "Segoe UI"
    r.font.size = Pt(11.5)
    r.font.color.rgb = DARK_TEXT


# =========================================================
# SLIDE 33: THANK YOU
# =========================================================
s33 = new_slide(footer=False)
s33.shapes.add_picture(os.path.join(ASSETS, "thank_you.png"), Inches(0), Inches(0), width=Inches(13.333), height=Inches(7.5))

prs.save(OUT_PPT)
print(f"Saved {OUT_PPT} with {len(prs.slides)} slides.")
