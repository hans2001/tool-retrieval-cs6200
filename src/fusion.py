"""Rank fusion and per-server diversification.

  rrf(runs)          Reciprocal Rank Fusion: score(t) = sum over runs of 1 / (K + rank). K = 60 (Cormack et al. 2009).
  server_cap(ranked) keep at most CAP tools of one server in the ranking; the rest are pushed below
                     (the fix for the "sibling flood" in the report, 5.2). CAP = 2 was fixed BEFORE running:
                     a multi-ability request needs 2-3 abilities, usually from different servers, and 2 per
                     server still leaves room for a sibling alternative (e.g. send_message vs send-message).

Runs written (top 100 per query):
  hybrid            RRF(bm25_stem_srv, dense_srv)
  bm25_srv_cap      server_cap(bm25_stem_srv)
  hybrid_cap        server_cap(hybrid)

Usage: python src/fusion.py
"""
import collections
import pathlib

from bm25 import load_corpus
from evaluate import load_run

ROOT = pathlib.Path(__file__).resolve().parent.parent
RUNS = ROOT / "runs"
K, CAP = 60, 2


def rrf(rankings, k=K, depth=100):
    s = collections.defaultdict(float)
    for ranked in rankings:
        for r, t in enumerate(ranked[:depth], 1):
            s[t] += 1 / (k + r)
    return sorted(s, key=lambda t: -s[t])


def server_cap(ranked, server_of, cap=CAP):
    seen, head, tail = collections.Counter(), [], []
    for t in ranked:
        seen[server_of[t]] += 1
        (head if seen[server_of[t]] <= cap else tail).append(t)
    return head + tail


def write(name, ranked_by_qid, depth=100):
    with (RUNS / f"{name}.tsv").open("w", encoding="utf-8") as f:
        for qid, ranked in ranked_by_qid.items():
            for r, t in enumerate(ranked[:depth], 1):
                f.write(f"{qid}\t{r}\t{t}\t{1 / r:.4f}\n")   # score column = 1/rank (only the order matters)
    print("wrote", name)


def main():
    server_of = {d["id"]: d["server"] for d in load_corpus()}
    bm, de = load_run(RUNS / "bm25_stem_srv.tsv"), load_run(RUNS / "dense_srv.tsv")
    hybrid = {q: rrf([bm[q], de[q]]) for q in bm}
    write("hybrid", hybrid)
    write("bm25_srv_cap", {q: server_cap(r, server_of) for q, r in bm.items()})
    write("hybrid_cap", {q: server_cap(r, server_of) for q, r in hybrid.items()})


if __name__ == "__main__":
    main()
