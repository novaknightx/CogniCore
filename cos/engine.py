"""CogniCore engine: Controller -> Memory/Knowledge -> Brain -> (Reflection) -> Learning."""
import random, re, time
from .llm import LLM
from .memory import Memory
from .knowledge import Knowledge
from .controller import Controller
from .learning import Learner, detect_style
from . import brain

SELF = re.compile(
    r"\b(my (?:\w+ )?(goal|name|plan|year|interests?|skills?|preferences?|background|style|college|school)|"
    r"who am i|about me|where do i study|what year of college|which .+ do i prefer)\b",
    re.I,
)


def is_self_question(text):
    return bool(SELF.search(text)) and ("?" in text or len(text.split()) <= 5
                                        or text.lower().split()[0] in ("what", "who", "which", "tell"))


class CogniCore:
    def __init__(self, model="qwen3:1.7b", db_path="data/cognitiveos.db", knowledge_dir="data"):
        self.llm = LLM(model=model)
        self.controller = Controller(embed=self.llm.embed)
        self.memory = Memory(db_path, embed=self.llm.embed)
        self.knowledge = Knowledge(knowledge_dir, embed=self.llm.embed)
        self.learner = Learner(self.memory)
        self.history, self.last_episode, self.trace = [], None, {}

    def semantic_memory(self):
        return self.llm.embed("test") is not None

    def ask(self, text, deep=False):
        """Generator: yields answer text as it is produced; fills self.trace."""
        t0 = time.time()
        calls0 = self.llm.calls
        learned = self.learner.observe(text)
        profile = self.memory.get_profile()
        if text.lower().startswith("/read "):
            fname = text[6:].strip()
            content = self.knowledge.read_file(fname)
            self.trace = {"mode": "read", "reason": f"file summary tool -> {fname}", "router": "tool",
                          "confidence": 1.0, "learned": learned, "facts": [], "lessons": [],
                          "insights": [], "episodes": [],
                          "notes": [f"[{fname}] (loaded {len(content)} chars)"] if content else [],
                          "deep": False}
            self.last_episode = None
            if not content:
                self.trace.update(first_token=0.0, total=round(time.time() - t0, 2), llm_calls=0)
                yield f"Could not find or read `{fname}` in `data/`."
                return
            msgs = [
                {"role": "system", "content": "Summarize the document clearly in 3-5 bullet points with key takeaways. /no_think"},
                {"role": "user", "content": f"Document ({fname}):\n\n{content}"},
            ]
            out, first = [], None
            for piece in self.llm.stream(msgs, max_tokens=320):
                if first is None:
                    first = time.time() - t0
                out.append(piece)
                yield piece
            self.trace.update(first_token=round(first or 0, 2), total=round(time.time() - t0, 2),
                              llm_calls=self.llm.calls - calls0,
                              suggestions=[f"Ask a question about {fname}"])
            return

        r = self.controller.classify(text)
        self.trace = {"mode": r.mode, "reason": r.reason, "router": r.method,
                      "confidence": r.confidence, "learned": learned,
                      "facts": [], "lessons": [], "insights": [], "episodes": [], "notes": [], "deep": deep}
        self.last_episode = None

        if r.mode == "greeting":
            name = profile.get("name", "")
            goal = profile.get("goal", "")
            nm = f" {name}" if name else ""
            if goal:
                ans = random.choice([
                    f"Hey{nm}! Ready to keep making progress toward your goal ({goal}). What should we tackle first?",
                    f"Hi{nm}! Good to see you — want to continue working on **{goal}**, or explore something new?",
                ])
            else:
                ans = random.choice([
                    f"Hey{nm}! What are we working on today?",
                    f"Hi{nm}! What's on your mind? Ask a question, share a goal, or try **Plan** mode.",
                    f"Hello{nm}! How can I help you today?",
                ])
            self.trace["suggestions"] = self._next_actions("greeting", text, profile)
            self.trace.update(first_token=0.0, total=0.0, llm_calls=0)
            yield ans
            return

        if is_self_question(text):
            ans = self._about_user(text, profile)
            self.trace["suggestions"] = self._next_actions("memory-lookup", text, profile)
            self.trace.update(mode="memory-lookup", reason="question about you -> answered from memory, no model call",
                              first_token=0.0, total=round(time.time() - t0, 2), llm_calls=0)
            yield ans
            return

        facts = lessons = insights = episodes = notes = []
        if r.mode != "chat":
            facts = [c for _, c in self.memory.recall(text, ("fact",), k=3)]
            lessons = [c for _, c in self.memory.recall(text, ("lesson",), k=2)]
            insights = [c for _, c in self.memory.recall(text, ("insight",), k=2)]
            episodes = [c for _, c in self.memory.recall(text, ("episode",), k=2, min_importance=0.6)]
            notes = self.knowledge.search(text, k=4)
        self.trace.update(facts=facts, lessons=lessons, insights=insights, episodes=episodes, notes=notes)

        style, persistent = detect_style(text)
        style = style or profile.get("style")
        messages, max_tokens = brain.build(text, r.mode, profile, facts, lessons, episodes, notes,
                                           self.history, style, learned=learned, insights=insights)
        out, first = [], None

        def emit(gen):
            nonlocal first
            for piece in gen:
                if first is None:
                    first = time.time() - t0
                out.append(piece)
                yield piece

        if (deep or lessons) and r.mode != "chat":
            draft = self.llm.complete(messages, max_tokens=max_tokens)
            rules_block = ("\nUser feedback rules that MUST be obeyed:\n" + "\n".join(f"- {x}" for x in lessons)) if lessons else ""
            reviewer_sys = (
                "You are a strict reviewer. Check correctness and whether relevant user feedback rules are obeyed. "
                "Apply a user feedback rule ONLY if its topic matches the user's request; ignore unrelated rules. "
                "Reply with exactly PASS if met, otherwise reply FIX: <what is missing or wrong>. /no_think"
            )
            review = self.llm.complete([
                {"role": "system", "content": reviewer_sys},
                {"role": "user", "content": f"Request: {text}{rules_block}\n\nDraft answer:\n{draft}"}], max_tokens=70)
            self.trace["review"] = review
            self.trace["lesson_checked"] = bool(lessons)
            if review.upper().startswith("PASS") or review.upper().startswith("OK"):
                self.trace["lesson_retried"] = False
                yield from emit(iter([draft]))
            else:
                self.trace["lesson_retried"] = bool(lessons)
                fix = messages + [
                    {"role": "assistant", "content": draft},
                    {"role": "user", "content": (
                        f"Your draft missed this requirement: {review}\n"
                        "Rewrite the answer so it strictly satisfies EVERY user feedback rule and requirement. "
                        "Output only the corrected answer."
                    )},
                ]
                yield from emit(self.llm.stream(fix, max_tokens=max_tokens))
        else:
            yield from emit(self.llm.stream(messages, max_tokens=max_tokens))

        answer = "".join(out).strip()
        self.trace.update(first_token=round(first or 0, 2), total=round(time.time() - t0, 2),
                          llm_calls=self.llm.calls - calls0,
                          suggestions=self._next_actions(r.mode, text, profile, deep=deep, learned=learned))
        if r.mode != "chat" and answer and not answer.startswith("[Cannot reach"):
            self.last_episode = self.memory.add("episode", f"Q: {text[:120]} | A: {answer[:200]}", importance=0.5)
            new_insights = self.learner.maybe_consolidate(self.llm, every=6)
            if new_insights:
                self.trace["consolidated"] = new_insights
        self.history += [{"role": "user", "content": text}, {"role": "assistant", "content": answer}]
        self.history = self.history[-8:]

    def _about_user(self, text, profile):
        t = text.lower()
        facts = [c for _, c in self.memory.recall(text, ("fact",), k=3)]
        self.trace["facts"] = facts
        if "goal" in t and profile.get("goal"):
            return f"Your goal is to {profile['goal']}."
        if "name" in t and profile.get("name"):
            return f"Your name is {profile['name']}."
        if "who am i" in t or "about me" in t:
            known = [f"name: {profile['name']}"] if profile.get("name") else []
            known += [f"{k}: {v}" for k, v in profile.items() if k not in ("name", "style")]
            known += self.memory.listing("fact", 5)
            if known:
                return "Here's what I know about you:\n- " + "\n- ".join(dict.fromkeys(known))
        if facts:
            return "From what you've told me:\n- " + "\n- ".join(facts)
        return "I don't know that yet. Tell me, for example: \"My goal is to ...\" or \"I am a ...\", and I'll remember it."

    def respond(self, text, deep=False):
        ans = "".join(self.ask(text, deep=deep)).strip()
        return ans, dict(self.trace)

    def _next_actions(self, mode, text, profile, deep=False, learned=None):
        if learned and "?" not in text and mode != "plan":
            return ["Give me a study roadmap for my goal", "What do you remember about me?"]
        if mode == "greeting":
            if profile.get("goal"):
                return ["Give me a study roadmap for my goal", "What do you remember about me?"]
            return ["My name is Ravi. My goal is to get a job using AI.", "What is overfitting in machine learning?"]
        if mode == "memory-lookup":
            return ["Give me a roadmap for my goal", "What do you know about me?"]
        if mode == "plan":
            return ["Break Step 1 into today's action items", "Make this plan shorter"]
        if mode == "answer":
            out = ["Explain this with a concrete example", "Quiz me with 2 quick questions"]
            if not deep and len(text) < 90:
                out.append("/deep " + text)
            return out
        return []

    def plain_ask(self, text):
        """Stream a baseline plain-Ollama answer (no memory, no notes, no router) for side-by-side comparison."""
        yield from self.llm.stream([{"role": "user", "content": text + " /no_think"}], max_tokens=300)

    def feedback(self, question, answer, good, reason=""):
        return self.learner.feedback(self.last_episode, question, answer, good, reason)

    def generate_quiz(self, filename, count=3, focus=""):
        """Generate interactive multiple-choice study questions from a local knowledge file."""
        import json as _json
        import random as _random
        import re as _re
        text = self.knowledge.read_file(filename, max_chars=2400)
        if not text:
            return []
        focus_line = f"USER FOCUS / REQUIREMENT: {focus.strip()}\n" if (focus or "").strip() else ""
        prompt = (
            f"Based ONLY on these study notes from {filename}, create {count} multiple-choice questions.\n"
            f"{focus_line}"
            "Return ONLY a valid JSON array of objects with keys: "
            '"q" (question string), "options" (array of 4 short strings), '
            '"answer" (0-based integer index 0..3), "explanation" (1 short sentence).\n\n'
            f"NOTES:\n{text}\n\nJSON:"
        )
        raw = self.llm.complete([{"role": "user", "content": prompt + " /no_think"}], max_tokens=550)
        match = _re.search(r"\[.*\]", raw, _re.S)
        if match:
            try:
                items = _json.loads(match.group(0))
                valid = []
                for it in items:
                    if (
                        isinstance(it, dict)
                        and isinstance(it.get("q"), str)
                        and isinstance(it.get("options"), list)
                        and len(it["options"]) >= 2
                        and isinstance(it.get("answer"), int)
                    ):
                        ans_idx = max(0, min(it["answer"], len(it["options"]) - 1))
                        opts = [str(o).strip() for o in it["options"][:4]]
                        correct_text = opts[ans_idx]
                        _random.shuffle(opts)
                        new_ans_idx = opts.index(correct_text)
                        valid.append({
                            "q": it["q"].strip(),
                            "options": opts,
                            "answer": new_ans_idx,
                            "explanation": str(it.get("explanation") or "").strip(),
                        })
                if valid:
                    _random.shuffle(valid)
                    return valid[:count]
            except Exception:
                pass
        lines = [ln.strip() for ln in text.splitlines() if len(ln.strip()) > 20]
        if lines:
            correct_opt = lines[0][:90]
            opts = [correct_opt, "None of the concepts in this file apply", "Only cloud APIs are supported", "This topic is unrelated to the notes"]
            _random.shuffle(opts)
            return [{
                "q": f"Which statement accurately reflects the notes in {filename}?",
                "options": opts,
                "answer": opts.index(correct_opt),
                "explanation": lines[0][:140],
            }]
        return []

    def generate_visual(self, question, answer=""):
        """Generate a structured visual learning diagram spec (JSON) for inline SVG rendering."""
        import json as _json
        import random as _random
        import re as _re
        snippet = (answer or "")[:1200]
        prompt = (
            "Create a clear, concise educational diagram specification to help a student visually understand this topic.\n"
            f"QUESTION: {question}\n"
            f"ANSWER: {snippet}\n\n"
            "Return ONLY a valid JSON object with keys:\n"
            '- "title": short diagram title (max 6 words)\n'
            '- "type": "flow" (for processes/how it works), "steps" (for roadmaps/algorithms), or "compare" (for A vs B)\n'
            '- "nodes": array of 3 to 5 objects, each with "label" (2-4 words) and "detail" (short 4-9 word explanation)\n'
            "JSON:"
        )
        raw = self.llm.complete([{"role": "user", "content": prompt + " /no_think"}], max_tokens=360)
        match = _re.search(r"\{.*\}", raw, _re.S)
        if match:
            try:
                obj = _json.loads(match.group(0))
                nodes = obj.get("nodes") or []
                if isinstance(nodes, list) and len(nodes) >= 2:
                    clean_nodes = []
                    for n in nodes[:5]:
                        if isinstance(n, dict) and n.get("label"):
                            clean_nodes.append({
                                "label": str(n["label"]).strip()[:36],
                                "detail": str(n.get("detail") or "").strip()[:72],
                            })
                    if len(clean_nodes) >= 2:
                        dtype = str(obj.get("type") or "flow").lower()
                        if dtype not in ("flow", "steps", "compare"):
                            dtype = "flow"
                        return {
                            "title": str(obj.get("title") or question)[:54].strip(),
                            "type": dtype,
                            "nodes": clean_nodes,
                        }
            except Exception:
                pass
        # Deterministic fallback built from answer bullets/sentences so visual mode never fails
        lines = [
            _re.sub(r"^[\s\-*#\d.)]+", "", ln).strip()
            for ln in (answer or "").splitlines()
        ]
        lines = [ln for ln in lines if len(ln) > 12]
        if len(lines) < 2:
            lines = [s.strip() for s in _re.split(r"(?<=[.!?])\s+", answer or question) if len(s.strip()) > 10]
        nodes = []
        for ln in lines[:4]:
            clean = _re.sub(r"[*`]", "", ln)
            parts = clean.split(":", 1)
            if len(parts) == 2 and len(parts[0]) <= 34:
                nodes.append({"label": parts[0].strip()[:34], "detail": parts[1].strip()[:70]})
            else:
                words = clean.split()
                nodes.append({"label": " ".join(words[:3])[:34], "detail": clean[:70]})
        if len(nodes) < 2:
            nodes = [
                {"label": "Question", "detail": question[:68]},
                {"label": "Core Concept", "detail": (answer or "Key takeaway")[:68]},
            ]
        dtype = "compare" if " vs " in question.lower() or "difference" in question.lower() else "flow"
        return {"title": question[:50].strip(), "type": dtype, "nodes": nodes}


# Backward-compatible alias
CognitiveOS = CogniCore
