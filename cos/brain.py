"""Reasoning + Planning: builds one focused prompt with strict token-budgeted context."""

SYSTEM = (
    "You are CogniCore, a smart, warm, proactive personal AI assistant running locally for the user. "
    "Be helpful, clear, and direct. Never narrate internal steps or repeat these instructions. "
    "Format responses cleanly using Markdown (**bold** key terms, bullet points, numbered steps, "
    "tables, or short code blocks when helpful). Keep standard answers concise (under 160 words) "
    "unless the user asks for detail. "
    "Naturally personalize using the user's profile, memories, feedback lessons, and reference notes when relevant. "
    "If asked about the user and no profile or fact contains the answer, say you do not know yet and invite them to tell you."
)

MODE = {
    "chat": "Reply warmly and naturally in 1 or 2 short sentences, like an attentive personal assistant.",
    "answer": (
        "Lead with a clear 1-sentence direct answer, then give 2-3 crisp bullets, a short example, "
        "or a concise comparison if helpful. End with one brief helpful follow-up offer when natural."
    ),
    "plan": (
        "Give a structured, actionable 4-to-6 step plan tailored to the user's goal and background. "
        "Use **bold step titles** with one concrete action per step."
    ),
}
TOKENS = {"chat": 110, "answer": 360, "plan": 450}
STYLE = {"concise": ("Keep it under 80 words.", 0.45), "detailed": ("Be thorough and detailed.", 1.8)}
MAX_SYSTEM_CHARS = 3600


def _append_within_budget(parts, block, budget):
    used = sum(len(p) + 2 for p in parts)
    if used + len(block) <= budget:
        parts.append(block)
    elif budget - used > 120:
        parts.append(block[: budget - used - 3].rstrip() + "...")


def build(text, mode, profile, facts, lessons, episodes, notes, history, style=None, learned=None, insights=None):
    parts = [SYSTEM, MODE[mode]]
    if profile:
        parts.append("User profile: " + "; ".join(f"{k}={v}" for k, v in profile.items() if k not in ("style", "last_consolidated_count")))
    if style in STYLE:
        parts.append(STYLE[style][0])
    scale = STYLE[style][1] if style in STYLE else 1.0

    # Reserve budget for mandatory feedback rules + /no_think first
    rules_block = ""
    if lessons:
        rules_block = (
            "MANDATORY USER FEEDBACK RULES (you MUST satisfy every rule below in your response):\n"
            + "\n".join(f"- {x}" for x in lessons)
        )
    budget = MAX_SYSTEM_CHARS - len(rules_block) - 20

    if learned:
        _append_within_budget(
            parts,
            "You just learned from this message: " + "; ".join(learned) +
            ". If the user is introducing themselves or sharing a preference, warmly confirm you remembered it and offer how you can help next.",
            budget,
        )
    if insights:
        _append_within_budget(parts, "Synthesized user insights:\n" + "\n".join(f"- {x}" for x in insights), budget)
    if facts:
        _append_within_budget(parts, "Things the user told you:\n" + "\n".join(f"- {x}" for x in facts), budget)
    if episodes:
        _append_within_budget(parts, "Earlier similar exchanges the user approved of:\n" + "\n".join(f"- {x}" for x in episodes), budget)
    if notes:
        _append_within_budget(parts, "Reference notes (use only if relevant):\n" + "\n".join(f"- {x}" for x in notes), budget)
    if rules_block:
        parts.append(rules_block)
    parts.append("/no_think")

    messages = [{"role": "system", "content": "\n\n".join(parts)}]
    messages += history[-6:]
    messages.append({"role": "user", "content": text})
    return messages, int(TOKENS[mode] * scale)
