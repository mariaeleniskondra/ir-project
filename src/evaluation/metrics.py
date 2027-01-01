# Retrieval metrics: nDCG@10, MAP and P@5.
# Structure based on irlab/metrics.py (github.com/kalogeropo/IR_2026_bert).
import math

from config import MIN_RELEVANCE


# Documents that count as relevant for the binary metrics.
def relevant_docs(rels):
    return {doc_id for doc_id, grade in rels.items() if grade >= MIN_RELEVANCE}


# Fraction of the top k documents that are relevant.
def precision_at_k(ranked, rels, k):
    return len(relevant_docs(rels).intersection(ranked[:k])) / k


# Mean of the precision at the rank of each relevant document.
def average_precision(ranked, rels):
    relevant = relevant_docs(rels)
    if not relevant:
        return 0.0
    hits, total = 0, 0.0
    for pos, doc_id in enumerate(ranked, start=1):
        if doc_id in relevant:
            hits += 1
            total += hits / pos
    return total / len(relevant)


# Sum of the grades, discounted by log2(position + 1).
def dcg(grades):
    return sum(g / math.log2(pos + 1) for pos, g in enumerate(grades, start=1))


# DCG of the ranking divided by the DCG of the ideal ranking.
def ndcg_at_k(ranked, rels, k):
    ideal = dcg(sorted(rels.values(), reverse=True)[:k])
    if ideal == 0:
        return 0.0
    return dcg([rels.get(doc_id, 0) for doc_id in ranked[:k]]) / ideal


# Metrics of one run for each query: {qid: {metric: value}}.
def per_query(run, qrels):
    results = {}
    for qid, rels in qrels.items():
        ranked = [doc_id for doc_id, _ in run.get(qid, [])]
        results[qid] = {
            "nDCG@10": ndcg_at_k(ranked, rels, 10),
            "MAP": average_precision(ranked, rels),
            "P@5": precision_at_k(ranked, rels, 5),
        }
    return results


# Mean of each metric over all queries.
def evaluate(run, qrels):
    rows = list(per_query(run, qrels).values())
    return {m: sum(row[m] for row in rows) / len(rows) for m in rows[0]}


if __name__ == "__main__":
    qrels = {1: {1: 4, 3: 2, 2: 1}}
    run = {1: [(1, 5.0), (5, 4.0), (3, 3.0), (4, 2.0), (2, 1.0)]}
    for metric, value in evaluate(run, qrels).items():
        print(f"{metric}: {value:.3f}")