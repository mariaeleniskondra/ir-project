from elasticsearch import Elasticsearch

ES_URL = "http://localhost:9200"

def get_client():
    return Elasticsearch(ES_URL)

if __name__ == "__main__":
    print(get_client().info()["version"]["number"])