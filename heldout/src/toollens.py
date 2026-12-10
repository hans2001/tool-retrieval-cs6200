"""External replication on ToolLens (Qu et al., CIKM 2024; github.com/quchangle1/COLT, datasets/ToolLens).

Question: does splitting a request into one sub-query per tool (blind LLM decomposition + RRF) beat
retrieving with the whole request, on a collection whose labels we did not write?

Data (external/toollens/, downloaded 2026-12-08, not redistributed): 464 API tools, test qrels for
1,877 queries (each needs 1-3 tools, no substitutes). We use a random sample of 300 test queries
(seed 0, sample300.tsv); decompositions were written by Claude Haiku in a fresh context that saw
only the 300 request texts and the same prompt as data/decomp_blind.tsv (decomp_batch{0,1}.tsv).

Metrics per query (k = 10): R@10 = share of the needed tools in the top 10 (= capability recall,
each tool is one ability); COMP@10 = 1 if ALL needed tools are in the top 10 (COLT's metric);
nDCG@10 with binary gains.

Usage: python src/toollens.py   -> prints the table and writes results/toollens.txt
"""
import collections
import json
import math
import pathlib

import numpy as np

from bm25 import BM25
from fusion import rrf
from run_bm25 import stem_tokens
from run_dense import QUERY_PREFIX, Encoder
from significance import perm_test

ROOT = pathlib.Path(__file__).resolve().parent.parent
D = ROOT / "external" / "toollens"


def load():
    corpus = [json.loads(l) for l in (D / "corpus.jsonl").open(encoding="utf-8")]
    qrels = collections.defaultdict(set)
    for line in list((D / "qrels" / "test.tsv").open(encoding="utf-8"))[1:]:
        q, t, _ = line.rstrip("\n").split("\t")
        qrels[q].add(t)
    sample = [l.rstrip("\n").split("\t") for l in (D / "sample300.tsv").open(encoding="utf-8")]
    subs = collections.defaultdict(list)
    for f in sorted(D.glob("decomp_batch*.tsv")):
        for line in f.open(encoding="utf-8"):
            if "\t" in line:
                sid, sq = line.rstrip("\n").split("\t", 1)
                subs[sid.strip()].append(sq.strip())
    return corpus, qrels, sample, subs


def metrics(ranked, rel, k=10):
    top = ranked[:k]
    hit = [t in rel for t in top]
    dcg = sum(h / math.log2(i + 2) for i, h in enumerate(hit))
    idcg = sum(1 / math.log2(i + 2) for i in range(min(len(rel), k)))
    return {"R@10": sum(hit) / len(rel), "COMP@10": float(rel <= set(top)), "nDCG@10": dcg / idcg}


def main():
    corpus, qrels, sample, subs = load()
    ids = np.array([c["_id"] for c in corpus])
    missing = [sid for sid, _, _ in sample if sid not in subs]
    print(f"tools {len(ids)}, sampled queries {len(sample)}, decomposed {len(sample) - len(missing)}"
          f" (missing {missing[:5]}{'...' if len(missing) > 5 else ''})")
    bm = BM25([c["text"] for c in corpus], tokenizer=stem_tokens)
    enc = Encoder()
    cache = D / "emb_bge_small.npy"
    if cache.exists():
        dvec = np.load(cache)
    else:
        dvec = enc.encode([c["text"] for c in corpus]); np.save(cache, dvec)
    bm_rank = lambda text: list(ids[np.argsort(-np.array(bm.scores(text)))[:100]])
    de_rank = lambda vec: list(ids[np.argsort(-(dvec @ vec))[:100]])

    runs = collections.defaultdict(dict)
    for sid, qid, text in sample:
        qv = enc.encode([QUERY_PREFIX + text])[0]
        b, d = bm_rank(text), de_rank(qv)
        runs["bm25"][sid], runs["dense"][sid], runs["hybrid"][sid] = b, d, rrf([b, d])
        sq = subs.get(sid) or [text]                       # no decomposition -> fall back to the request
        sv = enc.encode([QUERY_PREFIX + s for s in sq])
        sb, sd = [bm_rank(s) for s in sq], [de_rank(v) for v in sv]
        runs["decomp_bm25"][sid], runs["decomp_dense"][sid], runs["decomp_hybrid"][sid] = rrf(sb), rrf(sd), rrf(sb + sd)
        runs["decomp_whole"][sid] = rrf(sb + sd + [b, d])       # + whole request (added after the first result)

    rel = {sid: qrels[qid] for sid, qid, _ in sample}
    per = {r: {sid: metrics(rk, rel[sid]) for sid, rk in v.items()} for r, v in runs.items()}
    sids = [s for s, _, _ in sample]
    with open(ROOT / "results" / "toollens_perquery.tsv", "w", encoding="utf-8") as f:   # for src/figures.py
        f.write("sid\tn_needed\t" + "\t".join(f"{r}:R@10" for r in runs) + "\n")
        for s in sids:
            f.write(f"{s}\t{len(rel[s])}\t" + "\t".join(f"{per[r][s]['R@10']:.4f}" for r in runs) + "\n")
    out = [f"ToolLens test sample: {len(sids)} queries, {len(ids)} tools; "
           f"needed tools per query {sorted(collections.Counter(len(rel[s]) for s in sids).items())}",
           f"{'run':15s} {'R@10':>6s} {'COMP@10':>8s} {'nDCG@10':>8s}"]
    for r in runs:
        m = {k: np.mean([per[r][s][k] for s in sids]) for k in ["R@10", "COMP@10", "nDCG@10"]}
        out.append(f"{r:15s} {m['R@10']:6.3f} {m['COMP@10']:8.3f} {m['nDCG@10']:8.3f}")
    out.append("\nsplit vs whole request (paired randomization test, 100k; bootstrap 95% CI of the difference):")
    rng = np.random.default_rng(0)
    for a, b in [("decomp_bm25", "bm25"), ("decomp_dense", "dense"), ("decomp_hybrid", "hybrid"), ("decomp_hybrid", "bm25"), ("decomp_whole", "hybrid")]:
        for k in ["R@10", "COMP@10"]:
            x = np.array([per[a][s][k] for s in sids]); y = np.array([per[b][s][k] for s in sids])
            d = x - y
            boot = d[rng.integers(0, len(d), (20000, len(d)))].mean(1)
            lo, hi = np.percentile(boot, [2.5, 97.5])
            out.append(f"  {a:14s} vs {b:7s} {k:8s} {d.mean():+.3f}  CI [{lo:+.3f}, {hi:+.3f}]"
                       f"  W/L {(d > 0).sum()}/{(d < 0).sum()}  p {perm_test(x, y):.4f}")
    # by number of needed tools
    out.append("\nR@10 by number of needed tools (whole request -> split, hybrid):")
    for n in [1, 2, 3]:
        g = [s for s in sids if len(rel[s]) == n]
        if g:
            out.append(f"  {n} tool(s), n={len(g):3d}: {np.mean([per['hybrid'][s]['R@10'] for s in g]):.3f} -> "
                       f"{np.mean([per['decomp_hybrid'][s]['R@10'] for s in g]):.3f}")
    nsub = [len(subs.get(s) or [1]) for s in sids]
    out.append(f"\nsub-queries per request: mean {np.mean(nsub):.2f}, distribution {sorted(collections.Counter(nsub).items())}")
    text = "\n".join(out)
    print(text)
    (ROOT / "results" / "toollens.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
