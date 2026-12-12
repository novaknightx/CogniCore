"""Reflection/learning: turns what the user says and rates into durable knowledge."""
import re

NAME = re.compile(r"\b(?:my name is|i am called|call me)\s+([A-Za-z][A-Za-z'-]{1,20})", re.I)
GOAL = re.compile(r"\b(?:i want to|my (?:new )?goal is(?: to)?|update my goal to|i aim to|i plan to)\s+(.+)", re.I)
REMEMBER_CMD = re.compile(r"^(?:please\s+)?(?:remember(?: that)?|note that)\s+(.+)", re.I)
FORGET_CMD = re.compile(r"^(?:please\s+)?forget(?: about)?\s+(.+)", re.I)
FACT_START = re.compile(r"^(i|i'm|i am|i've|i have|my)\b", re.I)
SHORT = re.compile(r"\b(shorter|short|brief|concise|crisp|to the point)\b", re.I)
LONG = re.compile(r"\b(more detail|in detail|in depth|detailed|elaborate|thorough)\b", re.I)
PERSIST = re.compile(r"\b(answers|replies|responses|prefer|always|from now|going forward)\b", re.I)
QUESTION_TOPIC = re.compile(r"^(?:what is|what are|how does|how do|how to|why does|why is|explain|teach me|define|tell me about|difference between)\s+(.+)", re.I)
EXAMPLE_PREF = re.compile(r"\b(with (?:an? )?example|give (?:me )?(?:an? )?example|real[- ]world example)\b", re.I)
STEP_PREF = re.compile(r"\b(step[- ]by[- ]step|steps to)\b", re.I)
BEGINNER_PREF = re.compile(r"\b(beginner|like i am 5|eli5|simple terms|simply)\b", re.I)


def detect_style(text):
    """Returns (style or None, persistent?)."""
    style = "concise" if SHORT.search(text) else "detailed" if LONG.search(text) else None
    return style, bool(style and PERSIST.search(text))


class Learner:
    def __init__(self, memory):
        self.memory = memory

    def observe(self, text):
        """Learn from the user's own statement or explicit remember/forget command."""
        learned = []
        fg = FORGET_CMD.match(text.strip())
        if fg:
            target = fg.group(1).strip(" .!?")
            if "goal" in target.lower():
                self.memory.set_profile("goal", "")
                learned.append("forgot: goal")
            hits = self.memory.recall(target, ("fact", "lesson", "insight"), k=3)
            for mid, content in hits:
                self.memory.delete(mid)
                learned.append(f"forgot: {content[:60]}")
            return learned

        rm = REMEMBER_CMD.match(text.strip())
        if rm:
            fact = rm.group(1).strip(" .!")
            if len(fact) > 3:
                self.memory.add("fact", fact, importance=0.85)
                learned.append(f"remembered: {fact}")

        m = NAME.search(text)
        if m:
            self.memory.set_profile("name", m.group(1).capitalize())
            learned.append(f"name={m.group(1).capitalize()}")
        style, persistent = detect_style(text)
        if style and persistent:
            self.memory.set_profile("style", style)
            learned.append(f"style={style}")
        if "?" not in text:
            g = GOAL.search(text)
            if g:
                goal = re.split(r"(?<=[.!?])\s|\n", g.group(1))[0].strip(" .!")[:120]
                self.memory.set_profile("goal", goal)
                learned.append(f"goal={goal}")
            for s in re.split(r"(?<=[.!?])\s+|\n+", text):
                s = s.strip()
                s = s.rstrip(" .!")
                if 8 < len(s) < 200 and FACT_START.match(s):
                    self.memory.add("fact", s, importance=0.6)
                    learned.append(f"fact: {s}")
        else:
            qt = QUESTION_TOPIC.match(text.strip())
            topic = (qt.group(1) if qt else text.strip()).rstrip(" ?.!")[:80]
            if len(topic) >= 4:
                self.memory.add("fact", f"User asked about: {topic}", importance=0.45)
                learned.append(f"interest: {topic}")

        if EXAMPLE_PREF.search(text) and PERSIST.search(text):
            self.memory.add("lesson", "General preference -> MUST include a concrete real-world example.", importance=0.88)
            learned.append("pref: examples")
        if STEP_PREF.search(text) and PERSIST.search(text):
            self.memory.add("lesson", "General preference -> MUST explain step by step.", importance=0.88)
            learned.append("pref: step-by-step")
        if BEGINNER_PREF.search(text) and PERSIST.search(text):
            self.memory.add("lesson", "General preference -> MUST use simple beginner-friendly terms.", importance=0.88)
            learned.append("pref: beginner-friendly")
        return learned

    def record_quiz(self, filename, topic, correct):
        """Learn from quiz outcomes: track score in profile, reinforce mastery, turn misses into lessons."""
        prof = self.memory.get_profile()
        try:
            total = int(prof.get("quiz_total", "0")) + 1
            right = int(prof.get("quiz_correct", "0")) + (1 if correct else 0)
        except ValueError:
            total, right = 1, (1 if correct else 0)
        pct = round((right / total) * 100)
        self.memory.set_profile("quiz_total", str(total))
        self.memory.set_profile("quiz_correct", str(right))
        self.memory.set_profile("quiz_accuracy", f"{right}/{total} ({pct}%)")

        clean_topic = (topic or "").strip()[:120]
        if not clean_topic:
            return
        if correct:
            self.memory.add("fact", f"Mastered topic in {filename}: {clean_topic}", importance=0.6)
        else:
            self.memory.add("fact", f"Weak topic to review in {filename}: {clean_topic}", importance=0.85)
            self.memory.add(
                "lesson",
                f"Topic '{clean_topic[:70]}' -> MUST explain simply with a concrete example because user missed it in a quiz.",
                importance=0.92,
            )

    def feedback(self, episode_id, question, answer, good, reason=""):
        if good:
            if episode_id:
                self.memory.set_importance(episode_id, 0.9)
            return "Saved: I'll reuse what worked here."
        if episode_id:
            self.memory.set_importance(episode_id, 0.1)   # never reuse a bad answer
        if reason:
            self.memory.add("lesson", f"Topic '{question[:70]}' -> MUST follow rule: {reason}", importance=0.95)
            return "Learned. That rule will strictly shape future answers."
        return "Noted. I won't reuse that answer."

    def consolidate(self, llm):
        """Generative-Agents reflection: synthesize recent episodes & lessons into durable insights + decay unused."""
        episodes = self.memory.listing("episode", 6)
        lessons = self.memory.listing("lesson", 4)
        facts = self.memory.listing("fact", 4)
        if len(episodes) + len(lessons) < 3:
            self.memory.decay_unused()
            return []
        bundle = []
        if facts:
            bundle.append("Facts:\n" + "\n".join(f"- {x}" for x in facts))
        if lessons:
            bundle.append("Feedback lessons:\n" + "\n".join(f"- {x}" for x in lessons))
        if episodes:
            bundle.append("Recent interactions:\n" + "\n".join(f"- {x}" for x in episodes))
        raw = llm.complete([
            {
                "role": "system",
                "content": (
                    "You are a cognitive memory consolidator. Synthesize 1 or 2 concise, durable high-level "
                    "insights about the user's preferences, learning patterns, or goals from these logs. "
                    "Output one plain sentence per line (no bullets, no numbering). /no_think"
                ),
            },
            {"role": "user", "content": "\n\n".join(bundle)},
        ], max_tokens=120)
        created = []
        if raw and not raw.startswith("[Cannot reach"):
            for line in raw.splitlines():
                line = line.strip(" -*•0123456789.")
                if 12 < len(line) < 180:
                    self.memory.add("insight", line, importance=0.92)
                    created.append(line)
                    if len(created) >= 2:
                        break
        self.memory.decay_unused()
        ep_total = self.memory.counts().get("episode", 0)
        self.memory.set_profile("last_consolidated_count", str(ep_total))
        return created

    def maybe_consolidate(self, llm, every=6):
        ep_total = self.memory.counts().get("episode", 0)
        last = int(self.memory.get_profile().get("last_consolidated_count", "0") or 0)
        if ep_total - last >= every:
            return self.consolidate(llm)
        return []
