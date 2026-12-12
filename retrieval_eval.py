"""IR Retrieval Benchmark: Sparse BM25 vs. Dense Embeddings vs. Hybrid RRF (Recall@3 & MRR)."""
import json
from cos.knowledge import Knowledge
from cos.llm import LLM

RETRIEVAL_QUERIES = [
    # Exact / near-exact queries
    ("What is overfitting in machine learning?", "overfitting occurs"),
    ("Newton's second law force and acceleration", "force equals mass times acceleration"),
    ("What is a Python dictionary?", "key-value pairs"),
    ("What does GPU stand for?", "graphics processing unit"),
    ("How does backpropagation work?", "computes gradients"),
    ("Law of conservation of energy", "cannot be created or destroyed"),
    # Paraphrased / synonym queries where pure BM25 can miss
    ("why do models memorize noise in training data?", "overfitting occurs"),
    ("reusing an existing pretrained model for a different problem", "transfer learning"),
    ("learning from labeled examples with known answers", "supervised learning"),
    ("stored energy from height above the ground", "potential energy"),
    ("hardware chip for fast parallel matrix math in deep learning", "graphics processing unit"),
    ("repeating a block of statements multiple times in python", "loop in python"),
]


def eval_mode(kb, mode, k=3):
    hits = 0
    rr_sum = 0.0
    per_q = []
    for query, target in RETRIEVAL_QUERIES:
        results = kb.search(query, k=k, mode=mode)
        rank = 0
        for idx, res in enumerate(results, 1):
            if target in res.lower():
                rank = idx
                break
        if rank > 0:
            hits += 1
            rr_sum += 1.0 / rank
        per_q.append({"query": query, "rank": rank, "top": results[0][:90] if results else ""})
    n = len(RETRIEVAL_QUERIES)
    return {
        "recall_at_3": round(hits / n, 4),
        "hits": hits,
        "total": n,
        "mrr": round(rr_sum / n, 4),
        "details": per_q,
    }


def main():
    llm = LLM()
    kb = Knowledge("data", embed=llm.embed)
    out = {}
    print(f"{'Mode':10} {'Recall@3':12} {'MRR':>8}")
    print("-" * 34)
    for mode in ("bm25", "dense", "hybrid"):
        res = eval_mode(kb, mode, k=3)
        out[mode] = {k: v for k, v in res.items() if k != "details"}
        print(f"{mode:10} {res['hits']}/{res['total']} ({res['recall_at_3']:.2f})  {res['mrr']:>6.4f}")
    out["details"] = eval_mode(kb, "hybrid", k=3)["details"]
    with open("retrieval_eval_results.json", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=2)
    print("Saved retrieval_eval_results.json")


if __name__ == "__main__":
    main()
