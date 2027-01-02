# Build the inverted index from cf_documents and store it in Elasticsearch.
import math
from collections import Counter, defaultdict

from elasticsearch import helpers

from config import DOC_STATS_INDEX, DOCS_INDEX, INVERTED_INDEX, META_INDEX
from src.es_client import get_client
from src.preprocessing import preprocess

INVERTED_MAPPINGS = {
    "properties": {
        "term": {"type": "keyword"},
        "df": {"type": "integer"},
        "postings": {"type": "object", "enabled": False},
    }
}
DOC_STATS_MAPPINGS = {
    "properties": {
        "doc_id": {"type": "integer"},
        "length": {"type": "integer"},
        "norm": {"type": "double"},
    }
}
META_MAPPINGS = {
    "properties": {
        "n_docs": {"type": "integer"},
        "avg_length": {"type": "double"},
    }
}


# Read the documents from Elasticsearch as {doc_id: terms}.
def load_terms(es):
    docs = {}
    for hit in helpers.scan(es, index=DOCS_INDEX):
        d = hit["_source"]
        docs[d["doc_id"]] = preprocess(d["title"] + " " + d["abstract"])
    return dict(sorted(docs.items()))


# Return {term: [(doc_id, tf), ...]}.
def build_postings(docs):
    postings = defaultdict(list)
    for doc_id, terms in docs.items():
        for term, tf in Counter(terms).items():
            postings[term].append((doc_id, tf))
    return postings


# Return {doc_id: norm} of the tf-idf document vectors.
def compute_norms(postings, n_docs):
    squares = defaultdict(float)
    for plist in postings.values():
        idf = math.log(n_docs / len(plist))
        for doc_id, tf in plist:
            squares[doc_id] += (tf * idf) ** 2
    return {doc_id: math.sqrt(s) for doc_id, s in squares.items()}


# Recreate an index and store the given {id: record} entries.
def save(es, index, mappings, records):
    if es.indices.exists(index=index):
        es.indices.delete(index=index)
    es.indices.create(index=index, mappings=mappings,
                      settings={"number_of_replicas": 0})
    helpers.bulk(es, ({"_index": index, "_id": _id, "_source": record}
                      for _id, record in records.items()))
    es.indices.refresh(index=index)


def main():
    es = get_client()
    docs = load_terms(es)
    postings = build_postings(docs)
    norms = compute_norms(postings, len(docs))
    avg_length = sum(len(terms) for terms in docs.values()) / len(docs)

    save(es, INVERTED_INDEX, INVERTED_MAPPINGS, {
        term: {"term": term, "df": len(plist),
               "postings": [{"doc_id": doc_id, "tf": tf} for doc_id, tf in plist]}
        for term, plist in postings.items()
    })
    save(es, DOC_STATS_INDEX, DOC_STATS_MAPPINGS, {
        doc_id: {"doc_id": doc_id, "length": len(terms), "norm": norms[doc_id]}
        for doc_id, terms in docs.items()
    })
    save(es, META_INDEX, META_MAPPINGS, {
        "collection": {"n_docs": len(docs), "avg_length": avg_length}
    })

    print("Documents:", len(docs))
    print("Terms:", len(postings))
    print("Postings:", sum(len(plist) for plist in postings.values()))
    print("Average length:", round(avg_length, 2))


if __name__ == "__main__":
    main()