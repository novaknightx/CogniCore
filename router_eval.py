"""Evaluates Regex baseline vs. Trained Softmax ML Classifier (Accuracy, Macro-F1, Confusion Matrix)."""
import json
from cos.classifier import CLASSES
from cos.controller import Controller, _regex_route
from cos.llm import LLM

TEST_CASES = [
    # greetings (held out from TRAIN_DATA)
    ("hii", "greeting"),
    ("good evening!", "greeting"),
    ("hey there", "greeting"),
    ("hello!", "greeting"),
    ("hey buddy how's it going", "greeting"),
    ("yo", "greeting"),
    # casual chat
    ("how are you doing today?", "chat"),
    ("thanks a lot for helping me", "chat"),
    ("appreciate the help!", "chat"),
    ("that sounds awesome", "chat"),
    ("who are you and what can you do?", "chat"),
    ("catch you later, bye!", "chat"),
    # planning
    ("give me a roadmap to learn AI", "plan"),
    ("could you lay out steps to master Python?", "plan"),
    ("design a 4-week study schedule for machine learning", "plan"),
    ("how should I prepare for technical interviews?", "plan"),
    ("help me map out a path to become an ML engineer", "plan"),
    ("create a step by step guide to build a RAG app", "plan"),
    # factual / personal answer
    ("what is overfitting in machine learning?", "answer"),
    ("explain Newton's second law", "answer"),
    ("how does backpropagation work?", "answer"),
    ("define gradient descent briefly", "answer"),
    ("my name is Ravi and I study AI", "answer"),
    ("what is my career goal?", "answer"),
]


def macro_f1_and_cm(y_true, y_pred, labels):
    cm = {t: {p: 0 for p in labels} for t in labels}
    for t, p in zip(y_true, y_pred):
        cm[t][p] += 1
    f1s = {}
    for lbl in labels:
        tp = cm[lbl][lbl]
        fp = sum(cm[t][lbl] for t in labels if t != lbl)
        fn = sum(cm[lbl][p] for p in labels if p != lbl)
        prec = tp / (tp + fp) if (tp + fp) else 0.0
        rec = tp / (tp + fn) if (tp + fn) else 0.0
        f1s[lbl] = round(2 * prec * rec / (prec + rec), 4) if (prec + rec) else 0.0
    macro = round(sum(f1s.values()) / len(labels), 4)
    return macro, f1s, cm


def main():
    llm = LLM()
    ctrl = Controller(embed=llm.embed)
    ctrl._ensure_model()
    clf = ctrl._clf

    y_true, y_regex, y_soft = [], [], []
    print(f"{'Expected':9} {'Regex':9} {'Softmax':9} {'Conf':>5}  Query")
    print("-" * 74)
    for query, expected in TEST_CASES:
        r_rule = _regex_route(query)
        r_ml = ctrl.classify(query)
        y_true.append(expected)
        y_regex.append(r_rule.mode)
        y_soft.append(r_ml.mode)
        m1 = r_rule.mode + ("✓" if r_rule.mode == expected else "✗")
        m2 = r_ml.mode + ("✓" if r_ml.mode == expected else "✗")
        print(f"{expected:9} {m1:9} {m2:9} {r_ml.confidence:5.2f}  {query}")

    n = len(TEST_CASES)
    reg_acc = sum(t == p for t, p in zip(y_true, y_regex))
    ml_acc = sum(t == p for t, p in zip(y_true, y_soft))
    reg_f1, _, _ = macro_f1_and_cm(y_true, y_regex, CLASSES)
    ml_f1, per_class_f1, cm = macro_f1_and_cm(y_true, y_soft, CLASSES)

    print("-" * 74)
    if clf:
        print(f"Training loss curve: {clf.loss_history}   Train acc: {clf.train_acc}")
    print(f"Regex baseline:    {reg_acc}/{n} ({100 * reg_acc / n:.1f}%)  Macro-F1: {reg_f1}")
    print(f"Softmax ML router: {ml_acc}/{n} ({100 * ml_acc / n:.1f}%)  Macro-F1: {ml_f1}")
    print("Per-class F1:", per_class_f1)
    print("Confusion Matrix (rows=true, cols=pred):", cm)

    out = {
        "total": n,
        "regex_correct": reg_acc,
        "regex_pct": round(100 * reg_acc / n, 1),
        "regex_macro_f1": reg_f1,
        "softmax_correct": ml_acc,
        "softmax_pct": round(100 * ml_acc / n, 1),
        "softmax_macro_f1": ml_f1,
        "per_class_f1": per_class_f1,
        "confusion_matrix": cm,
        "loss_history": clf.loss_history if clf else [],
        "train_acc": clf.train_acc if clf else 0.0,
    }
    with open("router_eval_results.json", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print("Saved router_eval_results.json")


if __name__ == "__main__":
    main()
