from elasticsearch import helpers

from src.es_client import get_client
from src.ingest.parser import parse_documents

INDEX = "cf_documents"

MAPPINGS = {
    "properties": {
        "doc_id": {"type": "integer"},
        "title": {"type": "text"},
        "abstract": {"type": "text"},
        "subjects": {"type": "text"},
    }
}


def main():
    es = get_client()

    if es.indices.exists(index=INDEX):
        es.indices.delete(index=INDEX)
    es.indices.create(index=INDEX, mappings=MAPPINGS,
                      settings={"number_of_replicas": 0})

    actions = (
        {"_index": INDEX, "_id": d["doc_id"], "_source": d}
        for d in parse_documents()
    )
    helpers.bulk(es, actions)
    es.indices.refresh(index=INDEX)

    print("Στην Elasticsearch:", es.count(index=INDEX)["count"])


if __name__ == "__main__":
    main()