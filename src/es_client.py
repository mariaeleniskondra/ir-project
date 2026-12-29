from elasticsearch import Elasticsearch

from config import ES_URL


def get_client():
    return Elasticsearch(ES_URL)


if __name__ == "__main__":
    print(get_client().info()["version"]["number"])