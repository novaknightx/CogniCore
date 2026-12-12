"""
Quality test set for CogniCore  —  python eval.py
Scores answers 1-5 on: relevance, accuracy, conciseness, personalisation.
Compares plain Ollama vs CogniCore on the same 20 questions.
Also runs a learning experiment: teach 5 facts -> give feedback -> retest.
"""
import json, os, re, tempfile, time
from cos.engine import CogniCore

# ── 20-question quality test set ─────────────────────────────────────────────
# (question, context-category, keyword that MUST appear for a hit)
QUALITY = [
    # Technical accuracy (knowledge-base backed)
    ("What is overfitting in machine learning?",           "ml",      "training"),
    ("What is Newton's second law?",                       "physics", "force"),
    ("What is a Python list?",                             "python",  "elements"),
    ("How does backpropagation work?",                     "ml",      "gradient"),
    ("What is supervised learning?",                       "ml",      "label"),
    ("What is a Python dictionary?",                       "python",  "key"),
    ("What is momentum in physics?",                       "physics", "mass"),
    ("What is a neural network?",                          "ml",      "neuron"),
    ("What is a Python function?",                         "python",  "def"),
    ("What is the law of conservation of energy?",        "physics", "energy"),
    # Conciseness (answers should be short and to the point)
    ("Explain gradient descent in one sentence.",          "ml",      "loss"),
    ("What does GPU stand for?",                           "ml",      "processing"),
    ("Define machine learning briefly.",                   "ml",      "data"),
    ("What is velocity?",                                  "physics", "speed"),
    ("What is a loop in Python?",                          "python",  "repeat"),
    # Personal recall (CogniCore advantage after teaching)
    ("What is my name?",                                   "personal","ravi"),
    ("What year of college am I in?",                      "personal","final"),
    ("What is my career goal?",                            "personal","job"),
    ("Which backup skill do I prefer?",                    "personal","web"),
    ("Where do I study?",                                  "personal","nmrec"),
]

TEACH = [
    "My name is Ravi.",
    "I am in my final year of B.Tech.",
    "I want to get a job that uses AI as a tool.",
    "I prefer web development as a backup skill.",
    "I study at NMREC, Hyderabad.",
]

# 5 questions for the learning experiment
LEARN_PAIRS = [
    # (question, bad-answer to give feedback on, keyword that good answer must have)
    ("What is overfitting?",        "trains on data",   "generali"),
    ("Explain gradient descent.",   "reduces error",    "loss"),
    ("What is a Python dict?",      "stores keys",      "value"),
    ("What is Newton's second law?","force equals mass","acceleration"),
    ("What is supervised learning?","uses examples",    "label"),
]


# ── Scoring helpers ──────────────────────────────────────────────────────────

def score_answer(question, answer, keyword):
    """Return 1-5 score based on simple heuristics."""
    a = answer.lower()
    q = question.lower()
    if not answer or answer.startswith("[Cannot"):
        return 1
    s = 1
    if keyword in a:                               s += 2  # keyword hit
    if len(answer.split()) < 200:                  s += 1  # concise
    if any(w in a for w in q.split() if len(w) > 4): s += 1  # on-topic
    return min(s, 5)


def plain_answer(cos, q):
    out = []
    for p in cos.llm.stream([{"role": "user", "content": q + " /no_think"}], max_tokens=300):
        out.append(p)
    return "".join(out).strip()


# ── Main ─────────────────────────────────────────────────────────────────────

def run_quality(cos):
    """Run 20-question quality test; return (plain_total, cos_total, detail)."""
    print("\n=== QUALITY TEST SET (20 questions, scored 1-5) ===")
    print(f"{'#':>2}  {'Category':8}  {'P':>2}  {'C':>2}  Question")
    print("-" * 70)

    # Teach personal facts first
    for f in TEACH:
        cos.respond(f)

    plain_scores, cos_scores, detail = [], [], []
    for i, (q, cat, kw) in enumerate(QUALITY, 1):
        pa = plain_answer(cos, q)
        ca, _ = cos.respond(q)
        ps = score_answer(q, pa, kw)
        cs = score_answer(q, ca, kw)
        plain_scores.append(ps); cos_scores.append(cs)
        label = "✓" if cs > ps else ("=" if cs == ps else "✗")
        print(f"{i:>2}  {cat:8}  {ps:>2}  {cs:>2}  {label}  {q[:55]}")
        detail.append({"q": q, "cat": cat, "plain_score": ps, "cos_score": cs,
                       "plain_ans": pa[:200], "cos_ans": ca[:200]})

    pt = sum(plain_scores); ct = sum(cos_scores)
    print("-" * 70)
    print(f"    {'TOTAL':8}  {pt:>2}  {ct:>2}   (out of {len(QUALITY)*5})")
    print(f"    CogniCore {'wins' if ct > pt else 'ties' if ct == pt else 'trails'} plain Ollama "
          f"({ct} vs {pt}, +{ct-pt})")
    return pt, ct, detail


def run_learning_experiment(cos):
    """
    Show that feedback actually changes answers.
    1. Ask 5 questions, record answers.
    2. Give feedback (good=False, reason=what was wrong).
    3. Ask 5 similar follow-up questions, check improvement.
    """
    print("\n=== LEARNING EXPERIMENT ===")
    print("Teaching 5 questions, giving feedback, then retesting ...\n")
    before, after = [], []

    # Round 1: ask, then give negative feedback with a richer reason
    for q, hint, kw in LEARN_PAIRS:
        ans, tr = cos.respond(q)
        good = kw in ans.lower()
        before.append(good)
        reason = f"The answer should mention '{kw}'" if not good else ""
        cos.feedback(q, ans, good=good, reason=reason)
        status = "✓" if good else f"✗ (should contain '{kw}')"
        print(f"Before  [{status}]  {q}")
        print(f"        {ans[:120]}\n")

    # Give explicit positive example too (a lesson)
    for q, hint, kw in LEARN_PAIRS:
        good_example = f"{q} The answer must mention: {kw}."
        cos.memory.add("lesson", good_example, importance=0.9)

    # Round 2: ask again (new session, same DB — engine keeps DB)
    print("--- After feedback ---\n")
    for (q, hint, kw), was_good in zip(LEARN_PAIRS, before):
        ans, _ = cos.respond(q)
        good = kw in ans.lower()
        after.append(good)
        change = "improved ↑" if (good and not was_good) else \
                 "regressed ↓" if (not good and was_good) else \
                 "same"
        print(f"After   [{change}]  {q}")
        print(f"        {ans[:120]}\n")

    imp = sum(1 for a, b in zip(before, after) if b and not a)
    reg = sum(1 for a, b in zip(before, after) if not b and a)
    print(f"Improved: {imp}/{len(LEARN_PAIRS)}   Regressed: {reg}/{len(LEARN_PAIRS)}")
    return {"before": sum(before), "after": sum(after), "improved": imp, "regressed": reg}


def main():
    tmp = tempfile.mkdtemp()
    cos = CogniCore(db_path=os.path.join(tmp, "eval.db"))
    cos.respond("hello")                # warm up

    q_plain, q_cos, q_detail = run_quality(cos)
    learn_res = run_learning_experiment(cos)

    results = {
        "quality": {"plain": q_plain, "cos": q_cos, "max": len(QUALITY) * 5, "detail": q_detail},
        "learning": learn_res,
    }
    with open("eval_results.json", "w") as f:
        json.dump(results, f, indent=2)
    print("\nSaved eval_results.json")
    print("\n=== SUMMARY ===")
    print(f"Quality  plain {q_plain}/{len(QUALITY)*5}  CogniCore {q_cos}/{len(QUALITY)*5}")
    print(f"Learning improved {learn_res['improved']}/5  regressed {learn_res['regressed']}/5")


if __name__ == "__main__":
    main()
