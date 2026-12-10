"""Query-side expansion on top of bm25_stem (no document-side change), to compare with bm25_stem_srv.

  bm25_thes   hand-built thesaurus: each query word that is in THESAURUS also adds its tool-side synonyms
              at weight W_THES. Written by me from the user words in the queries and the verbs/nouns tools
              use; it was written after seeing the BM25 failures, so it is an OPTIMISTIC estimate (report it so).
  bm25_rm3    RM3 pseudo-relevance feedback (Lavrenko & Croft 2001; Abdul-Jaleel et al. 2004):
                P(w|R) = sum over the top fb_docs of  norm_score(d) * tf(w,d) / |d|
                new query = lam * P(w|Q) + (1 - lam) * top fb_terms of P(w|R)
              Parameters picked by 5-fold cross-validation over the 25 queries (folds stratified by type):
              each fold's queries are run with the setting that had the best mean capR@10 (ties: nDCG@10)
              on the OTHER 20 queries, so no query is scored with parameters tuned on itself.

Usage: python src/run_qexp.py   -> runs/bm25_thes.tsv, runs/bm25_rm3.tsv, runs/rm3_cv.tsv (chosen params per fold)
"""
import collections
import itertools
import pathlib

import numpy as np

from bm25 import BM25, load_corpus
from evaluate import load_qrels, load_queries, per_query
from run_bm25 import base_text, stem_tokens, write_run

ROOT = pathlib.Path(__file__).resolve().parent.parent
QRELS = ROOT / "data" / "qrels_draft.tsv"
W_THES = 0.5
STOP = set("a an the of to in on for and or my our me i we it is be this that with from by at as what which "
           "how are any all can will your you get use using given specific".split())

# user word -> words tools use (stemmed later). Keys are user-side words, not answers to particular queries.
THESAURUS = {
    "bug": "issue ticket", "crash": "error exception", "crashing": "error failing status",
    "ticket": "issue", "file": "create", "notify": "send message", "team": "channel",
    "chat": "message channel", "post": "send message", "email": "mail message", "emails": "mail message",
    "spend": "cost billing", "finances": "accounting profit loss balance transactions",
    "picture": "image photo", "photo": "image", "blog": "post article",
    "slow": "latency performance metrics traces", "website": "site web service",
    "remember": "memory knowledge", "decided": "notes knowledge", "pricing": "price",
    "doc": "document", "drive": "google file", "saved": "file stored",
    "directions": "route", "trip": "travel hotel lodging", "ready": "plan",
    "spreadsheet": "sheet rows", "numbers": "data query", "sales": "sql data",
    "meetings": "event calendar", "meeting": "event calendar", "invite": "event",
    "slot": "free availability", "free": "availability",
    "screenshot": "capture render image", "homepage": "website url",
    "papers": "publications academic arxiv", "research": "academic",
    "news": "search articles", "tables": "list schema",
    "translate": "translation", "pdf": "document convert",
    "build": "pipeline workflow ci", "failed": "failure logs", "fix": "pull request",
    "errors": "issues exceptions", "todo": "task", "follow": "task",
    "price": "quote", "bitcoin": "crypto btc", "pods": "kubernetes pod",
    "page": "url webpage scrape", "notes": "note", "save": "create write",
}


class WeightedBM25:
    """BM25 with weighted, already-stemmed query terms; per-term score vectors are cached."""

    def __init__(self, docs):
        self.bm = BM25(docs, tokenizer=stem_tokens)
        self.cache = {}

    def term_vec(self, t):
        if t not in self.cache:
            bm, v = self.bm, np.zeros(len(self.bm.tfs))
            if t in bm.idf:
                for i, (tf, dl) in enumerate(zip(bm.tfs, bm.lens)):
                    f = tf.get(t)
                    if f:
                        v[i] = bm.idf[t] * f * (bm.k1 + 1) / (f + bm.k1 * (1 - bm.b + bm.b * dl / bm.avglen))
            self.cache[t] = v
        return self.cache[t]

    def score(self, weights):
        return sum(w * self.term_vec(t) for t, w in weights.items())


def orig_weights(text):
    toks = stem_tokens(text)
    return {t: c / len(toks) for t, c in collections.Counter(toks).items()}


def thes_weights(text):
    w = collections.Counter(stem_tokens(text))
    for word in set(t for t in __import__("run_bm25").split_tokens(text)):
        for syn in stem_tokens(THESAURUS.get(word, "")):
            if syn not in w:
                w[syn] += W_THES
    return dict(w)


def rm3_weights(wbm, text, fb_docs, fb_terms, lam):
    q = orig_weights(text)
    s = wbm.score(q)
    top = np.argsort(-s)[:fb_docs]
    norm = s[top] / s[top].sum() if s[top].sum() > 0 else np.ones(len(top)) / len(top)
    rel = collections.Counter()
    for d, nd in zip(top, norm):
        tf, dl = wbm.bm.tfs[d], wbm.bm.lens[d]
        for t, f in tf.items():
            if t not in STOP and len(t) > 1 and not t.isdigit():
                rel[t] += nd * f / dl
    exp = dict(rel.most_common(fb_terms))
    z = sum(exp.values()) or 1
    out = collections.Counter({t: lam * w for t, w in q.items()})
    for t, w in exp.items():
        out[t] += (1 - lam) * w / z
    return dict(out)


def ranking(wbm, ids, weights, depth=100):
    s = wbm.score(weights)
    order = np.argsort(-s)[:depth]
    return [ids[i] for i in order], [float(s[i]) for i in order]


def folds(queries, k=5):
    order = sorted(queries, key=lambda q: (queries[q]["type"], q))
    return [order[i::k] for i in range(k)]


def main():
    corpus, queries, qrels = load_corpus(), load_queries(), load_qrels(QRELS)
    ids = [d["id"] for d in corpus]
    wbm = WeightedBM25([base_text(d) for d in corpus])

    write_run("bm25_thes", {q: ranking(wbm, ids, thes_weights(queries[q]["text"])) for q in queries})

    grid = list(itertools.product([3, 5, 10], [5, 10, 20], [0.3, 0.5, 0.7]))
    runs = {p: {q: ranking(wbm, ids, rm3_weights(wbm, queries[q]["text"], *p))[0] for q in queries} for p in grid}
    pq = {p: per_query(runs[p], queries, qrels) for p in grid}
    final, log = {}, []
    for i, test in enumerate(folds(queries)):
        train = [q for q in queries if q not in test]
        mean = lambda p, m: np.mean([pq[p][q][m] for q in train])
        best = max(grid, key=lambda p: (round(mean(p, "capR@10"), 6), round(mean(p, "nDCG@10"), 6)))
        log.append(f"fold{i}\t{','.join(test)}\tfb_docs={best[0]} fb_terms={best[1]} lam={best[2]}"
                   f"\ttrain capR@10={mean(best, 'capR@10'):.3f}")
        for q in test:
            final[q] = ranking(wbm, ids, rm3_weights(wbm, queries[q]["text"], *best))
    write_run("bm25_rm3", {q: final[q] for q in queries})
    (ROOT / "runs" / "rm3_cv.log").write_text("\n".join(log) + "\n", encoding="utf-8")
    print("\n".join(log))
    for q in ["Q10", "Q12", "Q22"]:
        p = [l for l in log if q in l][0].split("\t")[2]
        best = tuple(float(x.split("=")[1]) for x in p.split())
        w = rm3_weights(wbm, queries[q]["text"], int(best[0]), int(best[1]), best[2])
        print(q, "RM3 terms:", " ".join(t for t, _ in sorted(w.items(), key=lambda x: -x[1])[:12]))


if __name__ == "__main__":
    main()
