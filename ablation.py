"""Module Ablation Study: Plain LLM -> +Memory -> +Hybrid KB -> +Feedback -> +Reflexion (/deep)."""
import json, os, tempfile, time
from cos.engine import CogniCore

FACTS = [
    "My name is Ravi.",
    "I am a final year B.Tech student.",
    "My goal is to get a job using AI as a tool.",
    "I prefer web development as a backup skill.",
]

SUITE = [
    ("What is my name?", "ravi"),
    ("What is my career goal?", "tool"),
    ("Which backup skill do I prefer?", "web"),
    ("What happens when a model memorizes training noise?", "general"),
    ("Explain reusing a pretrained model for a new task.", "transfer"),
    ("What is the law of conservation of energy?", "transformed"),
    ("What is a Python dictionary?", "key"),
    ("Explain overfitting clearly.", "general"),
]


def run_config(name, use_memory=False, use_kb=False, use_feedback=False, deep=False):
    tmp = tempfile.mkdtemp()
    cos = CogniCore(db_path=os.path.join(tmp, "ablation.db"))
    cos.respond("hello")
    if use_memory:
        for f in FACTS:
            cos.respond(f)
    if not use_memory:
        cos.memory.recall = lambda *a, **kw: []
        cos.memory.get_profile = lambda: {}
    if not use_kb:
        cos.knowledge.search = lambda *a, **kw: []
    if use_feedback:
        cos.memory.add("lesson", "For overfitting questions: mention failing to generalize to new unseen data.", importance=0.95)

    hits, times = 0, []
    for q, kw in SUITE:
        t0 = time.time()
        if name == "Plain LLM":
            ans = "".join(cos.plain_ask(q)).strip()
        else:
            ans, _ = cos.respond(q, deep=deep)
        times.append(time.time() - t0)
        if kw in ans.lower():
            hits += 1
    avg_t = round(sum(times) / len(times), 2)
    print(f"{name:22}  score={hits}/{len(SUITE)} ({100*hits/len(SUITE):5.1f}%)  avg_time={avg_t}s")
    return {"config": name, "hits": hits, "total": len(SUITE), "pct": round(100 * hits / len(SUITE), 1), "avg_time": avg_t}


def main():
    print("\n=== MODULE ABLATION STUDY ===")
    rows = [
        run_config("Plain LLM", use_memory=False, use_kb=False),
        run_config("+ Semantic Memory", use_memory=True, use_kb=False),
        run_config("+ Hybrid Knowledge", use_memory=True, use_kb=True),
        run_config("+ Feedback Lessons", use_memory=True, use_kb=True, use_feedback=True),
        run_config("+ Reflexion (/deep)", use_memory=True, use_kb=True, use_feedback=True, deep=True),
    ]
    with open("ablation_results.json", "w", encoding="utf-8") as f:
        json.dump(rows, f, indent=2)
    print("Saved ablation_results.json")


if __name__ == "__main__":
    main()
