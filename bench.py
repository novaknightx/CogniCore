"""Measures CogniCore vs plain Ollama on the same model. Run: python bench.py"""
import json, os, tempfile, time
from cos.engine import CogniCore

SPEED = ["What is overfitting in machine learning?", "Explain Newton's second law.",
         "Give me a roadmap to learn AI.", "What is a Python dictionary?"]
FACTS = ["My name is Ravi.", "I am a final year B.Tech AI student.",
         "I want to get a job that uses AI as a tool.", "I prefer web development as a backup skill."]
RECALL = [("What is my name?", "ravi"), ("What year of college am I in?", "final"),
          ("What is my career goal?", "tool"), ("Which backup skill do I prefer?", "web")]


def plain(cos, q):
    t0, first, out = time.time(), None, []
    for p in cos.llm.stream([{"role": "user", "content": q + " /no_think"}], max_tokens=300):
        first = first or time.time() - t0
        out.append(p)
    return "".join(out), round(first or 0, 2), round(time.time() - t0, 2)


def main():
    tmp = tempfile.mkdtemp()
    cos = CogniCore(db_path=os.path.join(tmp, "bench.db"))
    cos.respond("hello")  # warm up model
    res = {"speed": [], "recall": {}}
    print("\n== Speed (same model) ==")
    for q in SPEED:
        _, f1, t1 = plain(cos, q)
        _, tr = cos.respond(q)
        res["speed"].append({"q": q, "plain": [f1, t1], "cos": [tr["first_token"], tr["total"]], "calls": tr["llm_calls"]})
        print(f"{q[:40]:40} plain first/total {f1}/{t1}s | CogniCore {tr['first_token']}/{tr['total']}s ({tr['llm_calls']} call)")
    print("\n== Personal recall (plain LLM cannot know these) ==")
    for f in FACTS:
        cos.respond(f)
    hit_c = hit_p = 0
    for q, key in RECALL:
        ans_c, _ = cos.respond(q)
        ans_p, _, _ = plain(cos, q)
        hit_c += key in ans_c.lower(); hit_p += key in ans_p.lower()
        print(f"{q:36} plain={'OK' if key in ans_p.lower() else 'miss'}  CogniCore={'OK' if key in ans_c.lower() else 'miss'}")
    res["recall"] = {"plain": hit_p, "cognitiveos": hit_c, "total": len(RECALL)}
    print(f"\nRecall score: plain {hit_p}/{len(RECALL)}  CogniCore {hit_c}/{len(RECALL)}")
    json.dump(res, open("bench_results.json", "w"), indent=2)
    print("Saved bench_results.json")


if __name__ == "__main__":
    main()
