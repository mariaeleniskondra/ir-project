# Shared project settings.

# Elasticsearch
ES_URL = "http://localhost:9200"
DOCS_INDEX = "cf_documents"
INVERTED_INDEX = "cf_inverted_index"
DOC_STATS_INDEX = "cf_doc_stats"
META_INDEX = "cf_meta"

# BM25
BM25_K1 = 1.2
BM25_B = 0.75

# Retrieval
TOP_K = 10

# Models
EMBEDDING_MODEL = "sentence-transformers/msmarco-MiniLM-L6-v3"
LLM_MODEL = "qwen2.5:1.5b"

# Evaluation
MIN_RELEVANCE = 2