"""Split (LLM sub-queries) vs whole request on any collection laid out like external/toollens/.

Generalises src/toollens.py (same systems, metrics, tests, output format) to a dataset name; design fixed in
external/DESIGN_more_datasets.md before running. Expects external/<name>/:
  corpus.jsonl (_id, text), qrels/test.tsv (header; query-id, corpus-id, score), sample300.tsv (sid, qid, text),
  decomp_batch*.tsv (sid <TAB> sub-query, written blind by Claude Haiku from request texts only)

Systems: bm25 (stemmed), dense (bge-small), hybrid = RRF(bm25, dense); decomp_* = each sub-query retrieved and all
rankings RRF-fused; decomp_whole = decomp_hybrid rankings + whole-request bm25 and dense rankings in one RRF.
Overlap = share of request words (stemmed, stopwords removed) found in the text of at least one needed tool
(same measure as src/toollens_analysis.py).

Usage: python src/external_eval.py <name> [--overlap-only]
  -> results/external_<name>.txt, results/external_<name>_perquery.tsv
  --overlap-only: label/overlap statistics only (no retrieval, no sub-queries needed; used for the design)
"""
import collections
import json
import pathlib
import sys

import numpy as np
from scipy.stats import spearmanr

from bm25 import BM25
from fusion import rrf
from run_bm25 import stem_tokens
from significance import perm_test
from toollens import metrics
from toollens_analysis import overlap, words

ROOT = pathlib.Path(__file__).resolve().parent.parent


def load(name):
    D = ROOT / "external" / name
    corpus = [json.loads(l) for l in (D / "corpus.jsonl").open(encoding="utf-8")]
    qrels = collections.defaultdict(set)
    for line in list((D / "qrels" / "test.tsv").open(encoding="utf-8"))[1:]:
        q, t, s = line.rstrip("\n").split("\t")
        if float(s) > 0:
            qrels[q].add(t)
    sample = [l.rstrip("\n").split("\t", 2) for l in (D / "sample300.tsv").open(encoding="utf-8")]
    subs = collections.defaultdict(list)
    for f in sorted(D.glob("decomp_batch*.tsv")):
        for line in f.open(encoding="utf-8"):
            if "\t" in line:
                sid, sq = line.rstrip("\n").split("\t", 1)
                if sq.strip():
                    subs[sid.strip()].append(sq.strip())
    return D, corpus, qrels, sample, subs


def overlap_stats(corpus, qrels, sample):
    text_of = {c["_id"]: c["text"] for c in corpus}
    ov = np.array([overlap(text, [text_of[t] for t in qrels[qid]]) for _, qid, text in sample])
    tool_words = [len(text_of[t].split()) for t in text_of]
    return ov, tool_words


def main(name, overlap_only=False):
    D, corpus, qrels, sample, subs = load(name)
    sids = [s for s, _, _ in sample]
    rel = {sid: qrels[qid] for sid, qid, _ in sample}
    ov, tool_words = overlap_stats(corpus, qrels, sample)
    nneed = collections.Counter(len(rel[s]) for s in sids)
    head = [f"{name} sample: {len(sids)} queries, {len(corpus)} tools; needed tools per query {sorted(nneed.items())}; "
            f"multi-tool share {sum(v for k, v in nneed.items() if k >= 2) / len(sids):.2f}",
            f"request-tool word overlap (needed tools): mean {ov.mean():.3f}, median {np.median(ov):.3f}; "
            f"tool text words median {np.median(tool_words):.0f}; request words median "
            f"{np.median([len(t.split()) for _, _, t in sample]):.0f}"]
    if overlap_only:
        print("\n".join(head))
        return
    missing = [sid for sid in sids if sid not in subs]
    head.append(f"sub-queries: {len(sids) - len(missing)} requests decomposed, {len(missing)} missing -> whole request used"
                f"{' ' + str(missing[:10]) if missing else ''}")
    print("\n".join(head))

    from run_dense import QUERY_PREFIX, Encoder   # heavy import only when retrieving
    ids = np.array([c["_id"] for c in corpus])
    bm = BM25([c["text"] for c in corpus], tokenizer=stem_tokens)
    enc = Encoder()
    cache = D / "emb_bge_small.npy"
    if cache.exists():
        dvec = np.load(cache)
    else:
        dvec = enc.encode([c["text"] for c in corpus]); np.save(cache, dvec)
    assert len(dvec) == len(ids)
    bm_rank = lambda text: list(ids[np.argsort(-np.array(bm.scores(text)))[:100]])
    de_rank = lambda vec: list(ids[np.argsort(-(dvec @ vec))[:100]])

    runs = collections.defaultdict(dict)
    for sid, qid, text in sample:
        qv = enc.encode([QUERY_PREFIX + text])[0]
        b, d = bm_rank(text), de_rank(qv)
        runs["bm25"][sid], runs["dense"][sid], runs["hybrid"][sid] = b, d, rrf([b, d])
        sq = subs.get(sid) or [text]
        sv = enc.encode([QUERY_PREFIX + s for s in sq])
        sb, sd = [bm_rank(s) for s in sq], [de_rank(v) for v in sv]
        runs["decomp_bm25"][sid], runs["decomp_dense"][sid], runs["decomp_hybrid"][sid] = rrf(sb), rrf(sd), rrf(sb + sd)
        runs["decomp_whole"][sid] = rrf(sb + sd + [b, d])

    per = {r: {sid: metrics(rk, rel[sid]) for sid, rk in v.items()} for r, v in runs.items()}
    with open(ROOT / "results" / f"external_{name}_perquery.tsv", "w", encoding="utf-8") as f:
        f.write("sid\tn_needed\toverlap\tn_sub\t" + "\t".join(f"{r}:R@10" for r in runs) + "\n")
        for s, o in zip(sids, ov):
            f.write(f"{s}\t{len(rel[s])}\t{o:.4f}\t{len(subs.get(s) or [1])}\t"
                    + "\t".join(f"{per[r][s]['R@10']:.4f}" for r in runs) + "\n")
    out = head + [f"{'run':15s} {'R@10':>6s} {'COMP@10':>8s} {'nDCG@10':>8s}"]
    for r in runs:
        m = {k: np.mean([per[r][s][k] for s in sids]) for k in ["R@10", "COMP@10", "nDCG@10"]}
        out.append(f"{r:15s} {m['R@10']:6.3f} {m['COMP@10']:8.3f} {m['nDCG@10']:8.3f}")
    out.append("\nsplit vs whole request (paired randomization test, 100k; bootstrap 95% CI of the difference):")
    rng = np.random.default_rng(0)
    for a, b in [("decomp_bm25", "bm25"), ("decomp_dense", "dense"), ("decomp_hybrid", "hybrid"), ("decomp_hybrid", "bm25"), ("decomp_whole", "hybrid")]:
        for k in ["R@10", "COMP@10", "nDCG@10"]:
            x = np.array([per[a][s][k] for s in sids]); y = np.array([per[b][s][k] for s in sids])
            d = x - y
            boot = d[rng.integers(0, len(d), (20000, len(d)))].mean(1)
            lo, hi = np.percentile(boot, [2.5, 97.5])
            out.append(f"  {a:14s} vs {b:7s} {k:8s} {d.mean():+.3f}  CI [{lo:+.3f}, {hi:+.3f}]"
                       f"  W/L {(d > 0).sum()}/{(d < 0).sum()}  p {perm_test(x, y):.4f}")
    out.append("\nR@10 by number of needed tools (whole request -> split, hybrid; -> split+whole):")
    for n in sorted(nneed):
        g = [s for s in sids if len(rel[s]) == n]
        out.append(f"  {n} tool(s), n={len(g):3d}: {np.mean([per['hybrid'][s]['R@10'] for s in g]):.3f} -> "
                   f"{np.mean([per['decomp_hybrid'][s]['R@10'] for s in g]):.3f}; -> "
                   f"{np.mean([per['decomp_whole'][s]['R@10'] for s in g]):.3f}")
    nsub = np.array([len(subs.get(s) or [1]) for s in sids])
    need = np.array([len(rel[s]) for s in sids])
    out.append(f"\nsub-queries per request: mean {nsub.mean():.2f} (needed tools mean {need.mean():.2f}), "
               f"distribution {sorted(collections.Counter(nsub.tolist()).items())}")
    gain = np.array([per["decomp_hybrid"][s]["R@10"] - per["hybrid"][s]["R@10"] for s in sids])
    rho = spearmanr(ov, gain)
    cuts = np.quantile(ov, [1 / 3, 2 / 3])
    terc = [gain[ov <= cuts[0]].mean(), gain[(ov > cuts[0]) & (ov <= cuts[1])].mean(), gain[ov > cuts[1]].mean()]
    out.append(f"overlap: mean {ov.mean():.3f}; split gain (decomp_hybrid - hybrid, R@10) vs overlap: Spearman rho "
               f"{rho.statistic:+.3f} (p = {rho.pvalue:.4f}); by overlap tercile (low, mid, high): "
               f"{terc[0]:+.3f} {terc[1]:+.3f} {terc[2]:+.3f}")
    text = "\n".join(out)
    print(text)
    (ROOT / "results" / f"external_{name}.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main(sys.argv[1], "--overlap-only" in sys.argv)
