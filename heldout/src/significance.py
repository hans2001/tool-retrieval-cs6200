"""Paired randomization (permutation) test on per-query scores (Smucker, Allan & Carterette 2007).

For a pair of runs A, B: d_q = score_A(q) - score_B(q). Under H0 the sign of each d_q is random,
so flip signs at random N times and count how often |mean| >= the observed |mean| (two-sided p).

Usage: python src/significance.py [--metric capR@10] [--qrels data/qrels_draft.tsv] BASELINE run2.tsv run3.tsv ...
       every run is compared with BASELINE (first run given). Also prints wins/ties/losses per query.
"""
import pathlib
import sys

import numpy as np

from evaluate import load_qrels, load_queries, load_run, per_query

N = 100_000


def perm_test(a, b, n=N, seed=0):
    d = np.asarray(a) - np.asarray(b)
    obs = abs(d.mean())
    signs = np.random.default_rng(seed).choice([-1, 1], size=(n, len(d)))
    return float(((np.abs((signs * d).mean(axis=1)) >= obs - 1e-12).sum() + 1) / (n + 1))


def main(args):
    metric, qrels_path = "capR@10", "data/qrels_draft.tsv"
    while args and args[0].startswith("--"):
        if args[0] == "--metric":
            metric = args[1]
        elif args[0] == "--qrels":
            qrels_path = args[1]
        args = args[2:]
    queries, qrels = load_queries(), load_qrels(qrels_path)
    qids = list(queries)
    score = {p: per_query(load_run(p), queries, qrels) for p in args}
    base = args[0]
    b = [score[base][q][metric] for q in qids]
    print(f"metric {metric}, baseline {pathlib.Path(base).stem} (mean {np.mean(b):.3f}), {N} permutations, n={len(qids)}")
    print(f"{'run':22s} {'mean':>6s} {'diff':>7s} {'W/T/L':>9s} {'p':>8s}")
    for p in args[1:]:
        a = [score[p][q][metric] for q in qids]
        w = sum(x > y for x, y in zip(a, b)); l = sum(x < y for x, y in zip(a, b))
        print(f"{pathlib.Path(p).stem:22s} {np.mean(a):6.3f} {np.mean(a) - np.mean(b):+7.3f} "
              f"{f'{w}/{len(qids) - w - l}/{l}':>9s} {perm_test(a, b):8.4f}")


if __name__ == "__main__":
    main(sys.argv[1:])
