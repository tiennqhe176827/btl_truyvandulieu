import numpy as np
from rank_bm25 import BM25Okapi
from src.common import terms

STOP=set('a an the and or of to in on is are was were be been being for from with by at as it that this which what who when where how do does did can would could has have had'.split())
def tokenize(text): return [t for t in terms(text) if t not in STOP]

class BM25:
    def __init__(self, corpus, k1=1.5, b=.75):
        self.corpus=corpus
        self.index=BM25Okapi([tokenize(p['title']+' '+p['text']) for p in corpus], k1=k1,b=b)
    def search(self, query, k=100):
        scores=self.index.get_scores(tokenize(query)); k=min(k,len(scores))
        # A full stable sort makes ties deterministic, including no lexical match.
        idx=np.argsort(-scores,kind='stable')[:k]
        return [(self.corpus[int(i)]['passage_id'],float(scores[i])) for i in idx]
