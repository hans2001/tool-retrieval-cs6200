"""BM25 baseline over data/corpus.jsonl.

Usage: python src/bm25.py "file a bug for this crash and notify the team on slack" [k]
"""
import json
import math
import pathlib
import re
import sys
from collections import Counter

ROOT = pathlib.Path(__file__).resolve().parent.parent
CORPUS = ROOT / "data" / "corpus.jsonl"


def tokenize(text):
    # split camelCase and snake_case tool names (list_tables, blockchainStatisticsLatest)
    text = re.sub(r"([a-z])([A-Z])", r"\1 \2", text)
    return re.findall(r"[a-z0-9]+", text.lower())


class BM25:
    def __init__(self, docs, k1=1.2, b=0.75, tokenizer=None):
        self.k1, self.b = k1, b
        self.tok = tokenizer or tokenize
        self.tfs = [Counter(self.tok(d)) for d in docs]
        self.lens = [sum(tf.values()) for tf in self.tfs]
        self.avglen = sum(self.lens) / len(self.lens)
        df = Counter(t for tf in self.tfs for t in tf)
        n = len(docs)
        # Robertson-Sparck Jones idf with +1 so very common terms never go negative
        self.idf = {t: math.log(1 + (n - d + 0.5) / (d + 0.5)) for t, d in df.items()}

    def scores(self, query):
        q = self.tok(query)
        out = []
        for tf, dl in zip(self.tfs, self.lens):
            s = 0.0
            norm = self.k1 * (1 - self.b + self.b * dl / self.avglen)
            for t in q:
                f = tf.get(t)
                if f:
                    s += self.idf[t] * f * (self.k1 + 1) / (f + norm)
            out.append(s)
        return out

    def search(self, query, k=10):
        s = self.scores(query)
        return sorted(range(len(s)), key=lambda i: s[i], reverse=True)[:k], s


def load_corpus():
    return [json.loads(line) for line in CORPUS.open(encoding="utf-8")]


if __name__ == "__main__":
    corpus = load_corpus()
    bm25 = BM25([d["text"] for d in corpus])
    query = sys.argv[1]
    k = int(sys.argv[2]) if len(sys.argv) > 2 else 10
    top, s = bm25.search(query, k)
    for rank, i in enumerate(top, 1):
        d = corpus[i]
        print(f"{rank:2d} {s[i]:6.2f} {d['id']} [{d['server']}] {d['tool']}: {d['description'][:80]}")
