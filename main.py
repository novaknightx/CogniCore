import sys
from cos.engine import CogniCore

HELP = """Commands:  /deep <question>  draft + self-review + revise (slower, better)
           /why      show what shaped the last answer
           /profile  what I know about you     /memory  lessons I learned
           /forget   wipe what I learned       quit"""


def show_why(t):
    if not t:
        print("Nothing yet."); return
    print(f"  mode: {t['mode']} ({t['reason']})")
    print(f"  model calls: {t.get('llm_calls')}   first word: {t.get('first_token')}s   total: {t.get('total')}s")
    for key, label in (("learned", "learned just now"), ("facts", "your facts used"),
                       ("lessons", "lessons used"), ("episodes", "past good answers used"), ("notes", "notes used")):
        for item in t.get(key, []):
            print(f"  {label}: {item}")
    if t.get("review"):
        print(f"  self-review: {t['review']}")


def main():
    print("CogniCore starting...")
    cos = CogniCore()
    print("Semantic memory:", "ON" if cos.semantic_memory() else "off (run: ollama pull nomic-embed-text)")
    if "name" not in cos.memory.get_profile():
        n = input("What's your name? ").strip()
        if n:
            cos.memory.set_profile("name", n.split()[0].capitalize())
    print(HELP + "\n")
    pending = None
    while True:
        try:
            text = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if not text:
            continue
        low = text.lower()
        if low in ("quit", "exit"):
            break
        if low == "/why":
            show_why(cos.trace); continue
        if low == "/profile":
            print(cos.memory.get_profile(), cos.memory.counts()); continue
        if low == "/memory":
            for l in cos.memory.listing("lesson") or ["(no lessons yet)"]:
                print(" -", l)
            continue
        if low == "/forget":
            if input("Wipe learned memory? (y/n): ").lower() == "y":
                cos.memory.clear(); print("Cleared.")
            continue
        if low == "/consolidate":
            ins = cos.learner.consolidate(cos.llm)
            print("Consolidated insights:", ins or "(need at least 3 episodes/lessons)")
            continue
        if low in ("y", "n") and pending:
            q, a = pending
            why = input("What was wrong? (Enter to skip): ").strip() if low == "n" else ""
            print(" ", cos.feedback(q, a, low == "y", why)); pending = None
            continue
        deep = low.startswith("/deep")
        if deep:
            text = text[5:].strip()
            if not text:
                continue
        print("CogniCore: ", end="", flush=True)
        parts = []
        for piece in cos.ask(text, deep=deep):
            parts.append(piece); print(piece, end="", flush=True)
        print(f"\n  [{cos.trace['mode']} | {cos.trace.get('total')}s]")
        pending = (text, "".join(parts)) if cos.last_episode else None
        if cos.last_episode:
            fb = input("Helpful? (y / n / Enter=skip): ").strip().lower()
            if fb == "y":
                print(" ", cos.feedback(text, "".join(parts), True))
            elif fb == "n":
                why = input("What was wrong? (Enter to skip): ").strip()
                print(" ", cos.feedback(text, "".join(parts), False, why))
            pending = None if fb in ("y", "n") else pending
        print()


if __name__ == "__main__":
    main()
