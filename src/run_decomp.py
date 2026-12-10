"""LLM query decomposition + RRF.

Each request is split into sub-queries (data/decomp.tsv, one per needed tool, written by an LLM from the
query text only). Every sub-query is retrieved on its own, and the rankings are fused with RRF (K = 60).

  decomp_bm25     sub-queries -> bm25_stem_srv            -> RRF
  decomp_hybrid   sub-queries -> bm25_stem_srv + dense_srv -> RRF over all 2 x n rankings
  decomp_whole    decomp_hybrid + the whole request's bm25_stem_srv and dense_srv rankings in the same RRF
                  (added 2026-12-08 AFTER the ToolLens result in 5.5; one fixed design, no tuning)

Usage: python src/run_decomp.py [decomp file in data/] [run-name suffix]   (needs data/emb_dense_srv.npy)
  e.g. python src/run_decomp.py decomp_blind.tsv _blind   -> runs/decomp_bm25_blind.tsv, runs/decomp_hybrid_blind.tsv
"""
import collections
import pathlib

import numpy as np

from bm25 import BM25, load_corpus
from fusion import rrf, write
from run_bm25 import srv_text, stem_tokens
from run_dense import QUERY_PREFIX, Encoder
from evaluate import load_queries

ROOT = pathlib.Path(__file__).resolve().parent.parent


def load_decomp(name="decomp.tsv"):
    d = collections.defaultdict(list)
    for line in (ROOT / "data" / name).open(encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        qid, sub = line.rstrip("\n").split("\t")
        d[qid].append(sub)
    return d


def main(name="decomp.tsv", suffix=""):
    corpus, subs = load_corpus(), load_decomp(name)
    ids = np.array([d["id"] for d in corpus])
    bm = BM25([srv_text(d) for d in corpus], tokenizer=stem_tokens)
    dvec = np.load(ROOT / "data" / "emb_dense_srv.npy")
    enc = Encoder()
    queries = load_queries()
    out_bm, out_hy, out_wh = {}, {}, {}
    for qid, sq in subs.items():
        bm_r = [list(ids[np.argsort(-np.array(bm.scores(s)))[:100]]) for s in sq]
        qv = enc.encode([QUERY_PREFIX + s for s in sq])
        de_r = [list(ids[np.argsort(-(dvec @ v))[:100]]) for v in qv]
        out_bm[qid] = rrf(bm_r)
        out_hy[qid] = rrf(bm_r + de_r)
        text = queries[qid]["text"]
        whole = [list(ids[np.argsort(-np.array(bm.scores(text)))[:100]]),
                 list(ids[np.argsort(-(dvec @ enc.encode([QUERY_PREFIX + text])[0]))[:100]])]
        out_wh[qid] = rrf(bm_r + de_r + whole)
    write("decomp_bm25" + suffix, out_bm)
    write("decomp_hybrid" + suffix, out_hy)
    write("decomp_whole" + suffix, out_wh)


if __name__ == "__main__":
    import sys
    main(*sys.argv[1:3])
