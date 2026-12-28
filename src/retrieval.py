"""Retrieval component (Topic 7): page-tracked chunks ranked with BM25.

No external model, service or dependency. Chunk text stays in private storage;
this module only loads whatever chunk file the caller points it to.
"""
import collections
import json
import math
import re
from pathlib import Path

STOP = frozenset("the a an of and or to in on for is are was were be by with as at from "
                 "that this it its which what who how does do did can".split())


def tokenize(text):
    return [w for w in re.findall(r"[a-z0-9]+", text.lower()) if w not in STOP and len(w) > 1]


class BM25:
    def __init__(self, docs, k1=1.5, b=0.75):
        self.k1, self.b = k1, b
        self.tf = [collections.Counter(tokenize(d)) for d in docs]
        self.dl = [sum(t.values()) for t in self.tf]
        self.avg = sum(self.dl) / len(docs)
        df = collections.Counter()
        for t in self.tf:
            df.update(t.keys())
        n_docs = len(docs)
        self.idf = {w: math.log(1 + (n_docs - n + 0.5) / (n + 0.5)) for w, n in df.items()}

    def scores(self, query):
        terms = tokenize(query)
        out = []
        for tf, dl in zip(self.tf, self.dl):
            s = 0.0
            for w in terms:
                f = tf.get(w, 0)
                if f:
                    norm = f + self.k1 * (1 - self.b + self.b * dl / self.avg)
                    s += self.idf[w] * f * (self.k1 + 1) / norm
            out.append(s)
        return out


def load_chunks(path):
    lines = Path(path).read_text(encoding="utf-8").splitlines()
    rows = [json.loads(x) for x in lines if x.strip()]
    for r in rows:
        if not {"chunk_id", "page", "text"} <= set(r):
            raise ValueError("bad_chunk_record")
    return rows


class Retriever:
    def __init__(self, chunks, k=3, min_score=5.5, k1=1.5, b=0.75):
        self.chunks, self.k, self.min_score = chunks, k, min_score
        self.bm25 = BM25([c["text"] for c in chunks], k1, b)

    def retrieve(self, query):
        sc = self.bm25.scores(query)
        order = sorted(range(len(sc)), key=lambda i: -sc[i])[: self.k]
        return [dict(chunk_id=self.chunks[i]["chunk_id"], page=self.chunks[i]["page"],
                     score=round(sc[i], 2), text=self.chunks[i]["text"])
                for i in order if sc[i] >= self.min_score]
