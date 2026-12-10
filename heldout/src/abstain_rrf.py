"""Reviewer check (W3): can the TRUE fused RRF score flag no-tool requests?

src/fusion.py writes 1/rank into the run files, so the run files cannot answer this. Here the fused score
sum_i 1/(K + rank_i) is recomputed with exactly the components of hybrid, split (hybrid) and split + whole, and the
top-1 fused score is used as a "some tool fits" signal. Because a request with more sub-queries has more rankings
to sum, the score is also given divided by the number of rankings (mean reciprocal rank contribution).

Usage (from heldout/): python src/abstain_rrf.py   -> prints, writes results/abstain_rrf.txt
"""
import collections
import csv
import pathlib

import numpy as np

from analyze_heldout import auroc
from bm25 import BM25, load_corpus
from run_bm25 import srv_text, stem_tokens
from run_dense import QUERY_PREFIX, Encoder
from run_decomp import load_decomp

ROOT = pathlib.Path(__file__).resolve().parent.parent
K, DEPTH = 60, 100


def fused_top1(rankings):
    s = collections.defaultdict(float)
    for ranking in rankings:
        for r, t in enumerate(ranking[:DEPTH], 1):
            s[t] += 1 / (K + r)
    return max(s.values())


def boot_auroc(pos, neg, n=5000, seed=0):
    rng = np.random.default_rng(seed)
    pos, neg = np.array(pos), np.array(neg)
    vals = [auroc(pos[rng.integers(0, len(pos), len(pos))], neg[rng.integers(0, len(neg), len(neg))]) for _ in range(n)]
    return np.percentile(vals, [2.5, 97.5])


def main():
    raw = {r["hid"]: r for r in csv.DictReader((ROOT / "data" / "queries_raw.tsv").open(encoding="utf-8"), delimiter="\t")}
    no_tool = [q for q in raw if raw[q]["n_abilities"] == "0"]   # H01 stays no-tool under the final labels
    ans = [q for q in raw if q not in no_tool]
    corpus, subs = load_corpus(), load_decomp("decomp_blind.tsv")
    ids = np.array([d["id"] for d in corpus])
    bm = BM25([srv_text(d) for d in corpus], tokenizer=stem_tokens)
    dvec = np.load(ROOT / "data" / "emb_dense_srv.npy")
    enc = Encoder()
    bm_rank = lambda text: list(ids[np.argsort(-np.array(bm.scores(text)))[:DEPTH]])
    de_rank = lambda texts: [list(ids[np.argsort(-(dvec @ v))[:DEPTH]]) for v in enc.encode([QUERY_PREFIX + t for t in texts])]
    score = {k: {} for k in ["hybrid", "split", "split+whole"]}
    norm = {k: {} for k in score}
    for q in raw:
        text, sq = raw[q]["text"], subs[q]
        whole = [bm_rank(text)] + de_rank([text])
        parts = [bm_rank(s) for s in sq] + de_rank(sq)
        for k, rk in [("hybrid", whole), ("split", parts), ("split+whole", parts + whole)]:
            score[k][q] = fused_top1(rk)
            norm[k][q] = score[k][q] / len(rk)
    out = [f"answerable {len(ans)}, no-tool {len(no_tool)}; AUROC of the top-1 fused RRF score (95% bootstrap CI)"]
    for name, d in [("raw sum", score), ("divided by #rankings", norm)]:
        for k in score:
            a = auroc([d[k][q] for q in ans], [d[k][q] for q in no_tool])
            lo, hi = boot_auroc([d[k][q] for q in ans], [d[k][q] for q in no_tool])
            out.append(f"  {k:12s} {name:22s} AUROC {a:.3f}  [{lo:.2f}, {hi:.2f}]")
    text = "\n".join(out)
    print(text)
    (ROOT / "results" / "abstain_rrf.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
