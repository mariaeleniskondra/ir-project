# Common interface for all retrieval models.
from abc import ABC, abstractmethod

from config import TOP_K


class Retriever(ABC):

    # Return [(doc_id, score)], best first. k=None returns the full ranking.
    @abstractmethod
    def search(self, query, k=TOP_K):
        pass


# Sort {doc_id: score} by score and break ties by doc_id.
def rank(scores, k=TOP_K):
    ranked = sorted(scores.items(), key=lambda item: (-item[1], item[0]))
    return ranked[:k]


if __name__ == "__main__":
    scores = {3: 1.5, 1: 0.7, 2: 1.5}
    print(rank(scores, k=2))
    print(rank(scores, k=None))