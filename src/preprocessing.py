# Shared preprocessing for BM25, VSM and Graph of Words.
# Structure based on irlab/lexical.py (github.com/kalogeropo/IR_2026_bert).
import re
from functools import lru_cache

from nltk.stem.snowball import SnowballStemmer

TOKEN_RE = re.compile(r"[a-z0-9]+")

STOPWORDS = frozenset("""
    a an and are as at be but by for if in into is it no not of on or such
    that the their then there these they this to was will with
""".split())

_stemmer = SnowballStemmer("english")


# Stem a token, caching repeated words.
@lru_cache(maxsize=None)
def stem(token):
    return _stemmer.stem(token)


# Turn a document or query into a list of index terms.
def preprocess(text):
    tokens = TOKEN_RE.findall(text.lower())
    tokens = [t for t in tokens if t not in STOPWORDS]
    tokens = [stem(t) for t in tokens]
    return tokens


if __name__ == "__main__":
    print(preprocess("What are the effects of calcium on the physical "
                     "properties of mucus from CF patients?"))