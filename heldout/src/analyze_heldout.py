"""Held-out analysis, as fixed in heldout/DESIGN.md before any result was seen.

Labels: judge A (Sonnet) = data/labelsA_*.tsv, judge B (Opus) = data/labelsB_*.tsv, both blind and independent.
Final label = the agreed label; on disagreement about "needed?" (2 vs not) or the ability, the third-pass file
data/adjudicated.tsv decides if present, else the row counts as NOT needed (conservative). Sensitivity: every
result is also given under judge A alone, judge B alone, strict (needed only if both say 2) and lenient (either).

Usage: python src/analyze_heldout.py   (run from heldout/)  -> prints, writes results/heldout.txt
"""
import collections
import csv
import pathlib

import numpy as np

from agreement import kappa
from significance import perm_test

ROOT = pathlib.Path(__file__).resolve().parent.parent
D = ROOT / "data"
RUNS = ["bm25_base", "bm25_stem", "bm25_stem_srv", "bm25_srv_cap", "dense", "dense_srv", "hybrid", "hybrid_cap",
        "bm25_thes", "bm25_rm3", "decomp_bm25_blind", "decomp_hybrid_blind", "decomp_whole_blind"]
RAW_SCORE_RUNS = ["bm25_base", "bm25_stem_srv", "dense", "dense_srv"]   # runs whose score is a real retrieval score


def read_labels(prefix):
    out = {}
    for f in sorted(D.glob(f"{prefix}_*.tsv")):
        for line in f.open(encoding="utf-8"):
            p = [x.strip() for x in line.rstrip("\n").split("\t")]
            if len(p) >= 3 and p[2] in {"0", "1", "2"}:
                out[p[0], p[1]] = (int(p[2]), p[3] if len(p) > 3 and p[2] != "0" else "-")
    return out


def read_run(name):
    run = collections.defaultdict(list)
    for line in (ROOT / "runs" / f"{name}.tsv").open(encoding="utf-8"):
        q, r, t, s = line.rstrip("\n").split("\t")[:4]
        run[q].append((int(r), t, float(s)))
    return {q: [(t, s) for _, t, s in sorted(v)] for q, v in run.items()}


def cap_recall(top, lab, q, caps):
    covered = {lab.get((q, t), (0, "-"))[1] for t in top if lab.get((q, t), (0, "-"))[0] == 2}
    return sum(c in covered for c in caps) / len(caps)


def auroc(pos, neg):
    """P(score of an answerable request > score of a no-tool request); ties count 1/2."""
    pos, neg = np.array(pos), np.array(neg)
    return float(((pos[:, None] > neg[None, :]).sum() + 0.5 * (pos[:, None] == neg[None, :]).sum()) / (len(pos) * len(neg)))


def main():
    raw = {r["hid"]: r for r in csv.DictReader((D / "queries_raw.tsv").open(encoding="utf-8"), delimiter="\t")}
    A, B = read_labels("labelsA"), read_labels("labelsB")
    adj = read_labels("adjudicated") if list(D.glob("adjudicated_*.tsv")) else {}
    keys = sorted(set(A) | set(B))
    out = [f"labels: judge A {len(A)}, judge B {len(B)}, union {len(keys)}, adjudicated {len(adj)}"]
    pairs = [(A.get(k, (0, "-"))[0], B.get(k, (0, "-"))[0]) for k in keys]
    for name, f, lv in [("0/1/2", lambda x: x, [0, 1, 2]), ("needed? (2 vs 0/1)", lambda x: int(x == 2), [0, 1])]:
        po, pe, k = kappa([(f(a), f(b)) for a, b in pairs], levels=lv)
        out.append(f"  A vs B {name:20s} agreement {po:.3f}  chance {pe:.3f}  kappa {k:.3f}")

    def final(k):
        a, b = A.get(k, (0, "-")), B.get(k, (0, "-"))
        if (a[0] == 2) == (b[0] == 2) and (a[0] != 2 or a[1] == b[1]):
            return (2, a[1]) if a[0] == 2 else (min(a[0], b[0]) if a[0] != b[0] else a[0], "-")
        return adj.get(k, (min(a[0], 1), "-"))
    def disagrees(k):
        a, b = A.get(k, (0, "-")), B.get(k, (0, "-"))
        return (a[0] == 2) != (b[0] == 2) or (a[0] == 2 and b[0] == 2 and a[1] != b[1])
    disagree = [k for k in keys if disagrees(k)]
    with (D / "disagree.tsv").open("w", encoding="utf-8") as f:   # input for the third pass
        for q, t in disagree:
            f.write(f"{q}\t{t}\tA={A.get((q, t), (0, '-'))}\tB={B.get((q, t), (0, '-'))}\n")
    out.append(f"  rows where A and B disagree on needed?/ability: {len(disagree)}")
    sets = {
        "final": {k: final(k) for k in keys},
        "judgeA": {k: A.get(k, (0, "-")) for k in keys},
        "judgeB": {k: B.get(k, (0, "-")) for k in keys},
        "strict": {k: (2, A[k][1]) if A.get(k, (0,))[0] == 2 and B.get(k, (0,))[0] == 2 else (1, "-") for k in keys},
        "lenient": {k: (2, A[k][1]) if A.get(k, (0,))[0] == 2 else (2, B[k][1]) if B.get(k, (0,))[0] == 2 else (0, "-") for k in keys},
    }
    runs = {r: read_run(r) for r in RUNS}
    qids = sorted(raw)

    # answerable or not, and needed abilities, from the FINAL labels (design: no-tool requests are re-checked)
    lab = sets["final"]
    caps, no_tool = {}, []
    for q in qids:
        n = int(raw[q]["n_abilities"])
        if n == 0:
            found = sorted({c for (qq, t), (r, c) in lab.items() if qq == q and r == 2})
            if found:
                caps[q] = found
                out.append(f"  {q} was written as no-tool, but the judges found needed tools for {found} -> moved to answerable")
            else:
                no_tool.append(q)
        else:
            caps[q] = [f"C{i}" for i in range(1, n + 1)]
    ans = [q for q in qids if q in caps]
    stratum = lambda q: "n1" if len(caps[q]) == 1 else "n2" if len(caps[q]) == 2 else "n3" if len(caps[q]) == 3 else "n4+"
    out.append(f"\nanswerable {len(ans)} (by number of abilities: {sorted(collections.Counter(map(stratum, ans)).items())}), "
               f"no-tool {len(no_tool)}: {no_tool}")
    for q in ans:  # abilities nobody can cover make the request harder for every system equally; report them
        unreachable = [c for c in caps[q] if not any(qq == q and r == 2 and cc == c for (qq, _), (r, cc) in lab.items())]
        if unreachable:
            out.append(f"  note {q}: no pooled tool judged needed for {unreachable}")

    for name, L in sets.items():
        sc = {r: np.array([cap_recall([t for t, _ in runs[r][q][:10]], L, q, caps[q]) for q in ans]) for r in RUNS}
        if name == "final":
            sc_final = sc
            with (ROOT / "results" / "perquery.tsv").open("w", encoding="utf-8") as f:   # for src/figures.py (fig4)
                f.write("qid\tstratum\t" + "\t".join(RUNS) + "\n")
                for i, q in enumerate(ans):
                    f.write(f"{q}\t{stratum(q)}\t" + "\t".join(f"{sc[r][i]:.4f}" for r in RUNS) + "\n")
            out.append(f"\n=== FINAL labels: capability recall@10 on {len(ans)} answerable held-out requests ===")
            out.append(f"{'run':22s} {'all':>6s} " + " ".join(f"{s:>6s}" for s in ["n1", "n2", "n3", "n4+"]) + "   p vs BM25")
            for r in RUNS:
                by = {s: np.mean([v for q, v in zip(ans, sc[r]) if stratum(q) == s] or [np.nan]) for s in ["n1", "n2", "n3", "n4+"]}
                p = "" if r == "bm25_base" else f"{perm_test(sc[r], sc['bm25_base']):.4f}"
                out.append(f"{r:22s} {sc[r].mean():6.3f} " + " ".join(f"{by[s]:6.3f}" for s in by) + f"   {p}")
            out.append("(Bonferroni threshold for 13 comparisons: 0.0038)")
        out.append(f"\n[{name}] primary comparisons (diff, 95% bootstrap CI, better/worse, p):")
        rng = np.random.default_rng(0)
        for a, b in [("decomp_hybrid_blind", "hybrid"), ("decomp_whole_blind", "hybrid"), ("decomp_hybrid_blind", "bm25_base"),
                     ("bm25_stem_srv", "bm25_base"), ("hybrid", "bm25_base")]:
            d = sc[a] - sc[b]
            lo, hi = np.percentile(d[rng.integers(0, len(d), (20000, len(d)))].mean(1), [2.5, 97.5])
            out.append(f"  {a:20s} vs {b:10s} {d.mean():+.3f} [{lo:+.3f}, {hi:+.3f}]  {(d > 0).sum()}/{(d < 0).sum()}"
                       f"  p={perm_test(sc[a], sc[b]):.4f}")

    out.append(f"\n=== No-tool requests ({len(no_tool)}): can the top-1 score tell them apart from answerable ones? ===")
    for r in RAW_SCORE_RUNS:
        top1 = {q: runs[r][q][0][1] for q in qids}
        out.append(f"  {r:14s} AUROC {auroc([top1[q] for q in ans], [top1[q] for q in no_tool]):.3f}  "
                   f"(mean top-1 answerable {np.mean([top1[q] for q in ans]):.3f}, no-tool {np.mean([top1[q] for q in no_tool]):.3f})")
    out.append("  RRF runs (hybrid, split, split+whole) keep only ranks (score = f(rank)), so their top-1 score is the same for every request:"
               " they cannot abstain by score. Every system returns 10 tools for every no-tool request.")
    out.append("\n=== Reviewer check: vs the strongest whole-request system on held-out (dense_srv), not pre-registered ===")
    rng = np.random.default_rng(0)
    for a in ["decomp_whole_blind", "decomp_hybrid_blind"]:
        d = sc_final[a] - sc_final["dense_srv"]
        lo, hi = np.percentile(d[rng.integers(0, len(d), (20000, len(d)))].mean(1), [2.5, 97.5])
        out.append(f"{a} vs dense_srv: {d.mean():+.3f} [{lo:+.3f}, {hi:+.3f}] better/worse {(d > 0).sum()}/{(d < 0).sum()}"
                   f" p={perm_test(sc_final[a], sc_final['dense_srv']):.4f}")
    out.append("\n=== Complete coverage@10 (capR@10 = 1), final labels, descriptive, not pre-registered ===")
    out.append(f"{'stratum':8s} {'n':>3s} {'hybrid':>7s} {'split+whole':>12s} {'coverable by pool':>18s}")
    coverable = {q: all(any(qq == q and r == 2 and cc == c for (qq, _), (r, cc) in lab.items()) for c in caps[q]) for q in ans}
    for s in ["n1", "n2", "n3", "n4+", "all"]:
        idx = [i for i, q in enumerate(ans) if s == "all" or stratum(q) == s]
        out.append(f"{s:8s} {len(idx):3d} {int(sum(sc_final['hybrid'][i] == 1 for i in idx)):7d} "
                   f"{int(sum(sc_final['decomp_whole_blind'][i] == 1 for i in idx)):12d} {sum(coverable[ans[i]] for i in idx):18d}")
    n_needed = [len({t for (qq, t), (r, _) in lab.items() if qq == q and r == 2}) for q in ans]
    out.append(f"distinct grade-2 tools per answerable request: median {np.median(n_needed):g}, range {min(n_needed)}-{max(n_needed)}")
    text = "\n".join(out)
    print(text)
    (ROOT / "results" / "heldout.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
