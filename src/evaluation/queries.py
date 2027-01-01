# Load the Cystic Fibrosis queries and relevance judgments.
# queries / qrels structure based on irlab/data.py (github.com/kalogeropo/IR_2026_bert).
import re

from src.ingest.parser import DATA_DIR, clean

QUERY_RE = re.compile(r"QN\s+(\d+)\s+QU\s+(.*?)\s+NR\s+(\d+)\s+RD\s+([\d\s]*)", re.DOTALL)
JUDGMENT_RE = re.compile(r"(\d+)\s+(\d{4})\b")


# Sum the scores of the four judges, e.g. "1222" -> 7.
def grade(scores):
    return sum(int(s) for s in scores)


# Return queries {qid: text} and qrels {qid: {doc_id: grade}}.
def load_queries(path=DATA_DIR / "cfquery"):
    queries, qrels = {}, {}
    for qid, text, n_relevant, judgments in QUERY_RE.findall(path.read_text()):
        qid = int(qid)
        queries[qid] = clean(text)
        qrels[qid] = {int(doc_id): grade(scores)
                      for doc_id, scores in JUDGMENT_RE.findall(judgments)}
        if len(qrels[qid]) != int(n_relevant):
            raise ValueError(f"Query {qid}: expected {n_relevant} documents")
    return queries, qrels


if __name__ == "__main__":
    queries, qrels = load_queries()
    print("Queries:", len(queries))
    print("Judgments:", sum(len(rels) for rels in qrels.values()))
    print(queries[1])
    print(len(qrels[1]), qrels[1][139])