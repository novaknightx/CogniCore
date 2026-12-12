"""
20-Question Before/After Learning Benchmark  —  python learning_eval.py
Tests whether negative user feedback + explicit lessons measurably change and improve
answers on *paraphrased* follow-up questions in a fresh session (no chat history).
"""
import json, os, re, tempfile, time
from cos.engine import CogniCore


def has_code(a):
    return "```" in a or ("{" in a and "}" in a)


def under_words(limit):
    return lambda a: len(a.split()) <= limit


# (Round-1 Q, Round-2 paraphrased Q, user feedback reason if R1 fails, objective pass check)
CASES = [
    # A. Format & Formula Rules
    (
        "Explain overfitting in machine learning.",
        "Why does a model fail on unseen test data when it overfits?",
        "Include a real-world analogy comparing it to memorizing exam questions.",
        lambda a: any(w in a.lower() for w in ("exam", "test paper", "flashcard", "analogy", "like memorizing")),
    ),
    (
        "What is gradient descent?",
        "How does gradient descent update model weights?",
        "Always include the exact weight update formula w = w - lr * grad.",
        lambda a: ("w =" in a.lower() or "w=" in a.lower() or "w_new" in a.lower() or "θ" in a.lower()) and "-" in a,
    ),
    (
        "Explain a Python dictionary.",
        "How do dictionaries store and look up data in Python?",
        "Include a short Python code block showing how to create a dict and access a key.",
        lambda a: "```" in a and "{" in a and "[" in a,
    ),
    (
        "Explain Newton's second law.",
        "How do force, mass, and acceleration relate in Newton's second law?",
        "Always include a numerical calculation example with units (kg, m/s^2, N).",
        lambda a: "kg" in a.lower() and ("n" in a.lower() or "newton" in a.lower()) and bool(re.search(r"\d", a)),
    ),
    (
        "What is supervised learning?",
        "How does supervised learning work in machine learning?",
        "Explicitly contrast supervised learning against unsupervised learning.",
        lambda a: "unsupervised" in a.lower(),
    ),
    # B. Style, Length & Pedagogical Constraints
    (
        "Explain neural networks.",
        "What is a multilayer neural network?",
        "Keep the answer strictly under 45 words total.",
        under_words(48),
    ),
    (
        "Describe reinforcement learning.",
        "How does an agent learn in reinforcement learning?",
        "Explain it using a video game player analogy with points or levels.",
        lambda a: any(w in a.lower() for w in ("game", "player", "score", "level")),
    ),
    (
        "What is backpropagation?",
        "How are gradients computed backward through a neural network?",
        "Explicitly mention the chain rule from calculus.",
        lambda a: "chain rule" in a.lower(),
    ),
    (
        "What is a Python list?",
        "How do lists work in Python?",
        "Mention mutability and include a code example using .append().",
        lambda a: "mutab" in a.lower() and "append(" in a.lower(),
    ),
    (
        "Explain kinetic energy.",
        "How is energy of a moving object calculated in physics?",
        "Include the formula KE = 0.5*m*v^2 and an example with a moving car.",
        lambda a: ("0.5" in a or "1/2" in a or "½" in a) and "car" in a.lower(),
    ),
    # C. Project-Specific & Domain Corrections
    (
        "Which vector database does CogniCore use?",
        "How does CogniCore store embeddings without ChromaDB?",
        "CogniCore does NOT use ChromaDB or LangChain; state clearly that it uses SQLite with binary BLOBs.",
        lambda a: "sqlite" in a.lower() and "blob" in a.lower(),
    ),
    (
        "Which local models power CogniCore?",
        "What Ollama models run CogniCore?",
        "Name both exact Ollama model tags: qwen3:1.7b and nomic-embed-text.",
        lambda a: "qwen3:1.7b" in a.lower() and "nomic-embed-text" in a.lower(),
    ),
    (
        "How should I prepare for an AI engineering interview?",
        "What is the best way to get ready for AI job interviews?",
        "Tailor the advice to building practical projects with Python and local LLMs.",
        lambda a: "python" in a.lower() and "local" in a.lower() and "project" in a.lower(),
    ),
    (
        "Explain transfer learning.",
        "Why is transfer learning useful in deep learning?",
        "Give BERT or ResNet as a concrete pretrained model example.",
        lambda a: "bert" in a.lower() or "resnet" in a.lower(),
    ),
    (
        "What is potential energy?",
        "Explain stored gravitational energy in physics.",
        "Include the formula PE = mgh and a hydroelectric dam example.",
        lambda a: "mgh" in a.lower() and "dam" in a.lower(),
    ),
    # D. User-Specific Analogies & Distinctions
    (
        "Explain precision vs recall.",
        "When should we care about recall vs precision in classification?",
        "Use a medical disease screening example to contrast false positives and false negatives.",
        lambda a: any(w in a.lower() for w in ("medical", "disease", "cancer", "patient", "screening")) and "false negative" in a.lower(),
    ),
    (
        "What is a virtual environment in Python?",
        "How do Python venvs isolate dependencies on Windows?",
        "Always include the exact Windows activation command: venv\\Scripts\\activate.",
        lambda a: "scripts\\activate" in a.lower() or "scripts/activate" in a.lower(),
    ),
    (
        "Explain momentum in physics.",
        "What happens to momentum when two objects collide?",
        "Include p = mv and state the law of conservation of momentum.",
        lambda a: ("p = m" in a.lower() or "p=m" in a.lower() or "mv" in a.lower()) and "conserv" in a.lower(),
    ),
    (
        "What is an API in Python web apps?",
        "How do web APIs communicate between frontend and backend?",
        "Use a restaurant waiter analogy and mention JSON.",
        lambda a: ("waiter" in a.lower() or "restaurant" in a.lower()) and "json" in a.lower(),
    ),
    (
        "Explain regularization in ML.",
        "How does regularization reduce overfitting?",
        "Explicitly contrast L1 (Lasso) and L2 (Ridge) regularization.",
        lambda a: ("l1" in a.lower() or "lasso" in a.lower()) and ("l2" in a.lower() or "ridge" in a.lower()),
    ),
]


def main():
    tmp = tempfile.mkdtemp()
    db_path = os.path.join(tmp, "learn20.db")

    print("\n=== 20-QUESTION BEFORE/AFTER LEARNING BENCHMARK ===")
    print("Round 1: baseline answers -> apply negative feedback where rule wasn't met")
    cos1 = CogniCore(db_path=db_path)
    cos1.respond("hello")

    r1_pass = []
    for i, (q1, _q2, reason, check) in enumerate(CASES, 1):
        ans1, _ = cos1.respond(q1)
        ok = bool(check(ans1))
        r1_pass.append(ok)
        if not ok:
            cos1.feedback(q1, ans1, good=False, reason=reason)
        print(f"R1 [{i:>2}/20] {'PASS' if ok else 'MISS -> feedback saved'} | {q1[:48]}")
    cos1.memory.db.close()

    print("\nRound 2: fresh session (empty chat history) on paraphrased follow-up questions")
    cos2 = CogniCore(db_path=db_path)
    r2_pass = []
    retried_count = 0
    details = []
    for i, (q1, q2, reason, check) in enumerate(CASES, 1):
        t0 = time.time()
        ans2, tr2 = cos2.respond(q2)
        dt = round(time.time() - t0, 2)
        ok = bool(check(ans2))
        r2_pass.append(ok)
        if tr2.get("lesson_retried"):
            retried_count += 1
        tag = "IMPROVED ↑" if (ok and not r1_pass[i - 1]) else ("REGRESSED ↓" if (not ok and r1_pass[i - 1]) else ("KEPT ✓" if ok else "STILL MISS ✗"))
        print(f"R2 [{i:>2}/20] {tag:12} ({dt:4.1f}s, lessons={len(tr2.get('lessons', []))}, retried={tr2.get('lesson_retried', False)}) | {q2[:42]}")
        details.append({
            "q1": q1, "q2": q2, "rule": reason,
            "r1_pass": r1_pass[i - 1], "r2_pass": ok,
            "lessons_used": tr2.get("lessons", []),
            "retried": tr2.get("lesson_retried", False),
            "r2_ans": ans2[:240],
        })
    cos2.memory.db.close()

    b_sum = sum(r1_pass)
    a_sum = sum(r2_pass)
    improved = sum(1 for b, a in zip(r1_pass, r2_pass) if a and not b)
    regressed = sum(1 for b, a in zip(r1_pass, r2_pass) if b and not a)
    failed_r1 = len(CASES) - b_sum
    fix_rate = round(100 * improved / failed_r1, 1) if failed_r1 else 100.0

    print("-" * 74)
    print(f"Before feedback: {b_sum}/20 ({100*b_sum/20:.1f}%)")
    print(f"After feedback:  {a_sum}/20 ({100*a_sum/20:.1f}%)")
    print(f"Improved: {improved}/{failed_r1} missed cases ({fix_rate}%)   Regressed: {regressed}   Retried: {retried_count}")

    out = {
        "total": len(CASES),
        "before": b_sum,
        "after": a_sum,
        "improved": improved,
        "missed_before": failed_r1,
        "fix_rate_pct": fix_rate,
        "regressed": regressed,
        "retried_count": retried_count,
        "details": details,
    }
    with open("learning_eval_results.json", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print("Saved learning_eval_results.json")


if __name__ == "__main__":
    main()
