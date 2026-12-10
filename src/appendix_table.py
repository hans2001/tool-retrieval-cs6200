"""Appendix C: every system on every metric, development and held-out (final labels), plus the
development results by request type, and the tool-name-splitting ablation (grade contract B+ (a)).

Labels: development = data/qrels_draft.tsv + data/concat_labels_opus.tsv; held-out = the final rule over
judge A/B labels (+ concatA/concatB), same as heldout/src/analyze_heldout.py and src/concat_control.py.
The extra concat pairs were never in any other run's top 10 (judged@10 = 1.0), so they cannot change any
other system's capR@k; they only enlarge the R@10 / nDCG@10 denominators.
bm25_nosplit (src/name_split_ablation.py) was run after pooling, so its unlabelled tools count as not
needed; its judged@10 is printed.

Usage: python src/appendix_table.py   -> results/appendix_table.md, results/name_split.txt
"""
import csv
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from evaluate import cap_recall, load_qrels, load_queries, load_run, ndcg, recall  # noqa: E402
from significance import perm_test  # noqa: E402

SYSTEMS = [("bm25_nosplit", "BM25, tool names not split"),
           ("bm25_base", "BM25 (baseline)"), ("bm25_stem", "+ stemming"), ("bm25_stem_srv", "+ server text"),
           ("bm25_srv_cap", "+ server text, max 2/server"), ("dense", "Dense (bge-small)"),
           ("dense_srv", "Dense + server text"), ("hybrid", "Hybrid (BM25 + dense, RRF)"),
           ("hybrid_cap", "Hybrid, max 2/server"), ("bm25_thes", "+ thesaurus"), ("bm25_rm3", "+ RM3"),
           ("decomp_bm25_blind", "Split request (BM25)"), ("decomp_hybrid_blind", "Split request (hybrid)"),
           ("decomp_whole_blind", "Split + whole request"), ("concat_hybrid_blind", "Concat control (not one of the 13)")]
METRICS = ["capR@5", "capR@10", "R@10", "nDCG@10"]


def per_query(run, judged_by_q, caps_by_q):
    out = {}
    for q, caps in caps_by_q.items():
        ranked, judged = run.get(q, []), judged_by_q.get(q, {})
        out[q] = {"capR@5": cap_recall(ranked, judged, caps, 5), "capR@10": cap_recall(ranked, judged, caps, 10),
                  "R@10": recall(ranked, judged, 10), "nDCG@10": ndcg(ranked, judged, 10),
                  "judged@10": sum(t in judged for t in ranked[:10]) / 10}
    return out


def f(x, n=3):
    """round half up at n decimals (0.7775 -> 0.778), so the table matches the text"""
    return f"{round(x + 1e-9, n):.{n}f}"


def mean(rows, m, qs=None):
    qs = list(rows) if qs is None else qs
    return float(np.mean([rows[q][m] for q in qs]))


def dev():
    queries = load_queries()
    qrels = load_qrels(ROOT / "data" / "qrels_draft.tsv")
    for q, t in load_qrels(ROOT / "data" / "concat_labels_opus.tsv").items():
        for tid, v in t.items():
            qrels[q].setdefault(tid, v)
    caps = {q: v["caps"] for q, v in queries.items()}
    return queries, {r: per_query(load_run(ROOT / "runs" / f"{r}.tsv"), qrels, caps) for r, _ in SYSTEMS}


def heldout_labels():
    """final held-out labels {qid: {tool: (rel, cap)}} and needed abilities {qid: [C1, ...]} (40 answerable)"""
    D = ROOT / "heldout" / "data"

    def read(files):
        L = {}
        for f in files:
            for line in f.open(encoding="utf-8"):
                x = [s.strip() for s in line.rstrip("\n").split("\t")]
                if len(x) >= 3 and x[2] in {"0", "1", "2"}:
                    L.setdefault((x[0], x[1]), (int(x[2]), x[3] if len(x) > 3 and x[2] != "0" else "-"))
        return L
    A = read(sorted(D.glob("labelsA_*.tsv")) + [D / "concatA.tsv"])
    B = read(sorted(D.glob("labelsB_*.tsv")) + [D / "concatB.tsv"])

    def final(k):
        a, b = A.get(k, (0, "-")), B.get(k, (0, "-"))
        if (a[0] == 2) == (b[0] == 2) and (a[0] != 2 or a[1] == b[1]):
            return (2, a[1]) if a[0] == 2 else (min(a[0], b[0]), "-")
        return (min(a[0], 1), "-")
    judged = {}
    for k in set(A) | set(B):
        judged.setdefault(k[0], {})[k[1]] = final(k)
    raw = {r["hid"]: r for r in csv.DictReader((D / "queries_raw.tsv").open(encoding="utf-8"), delimiter="\t")}
    caps = {}
    for q in sorted(raw):
        n = int(raw[q]["n_abilities"])
        if n:
            caps[q] = [f"C{i}" for i in range(1, n + 1)]
        else:
            found = sorted({c for (r, c) in judged.get(q, {}).values() if r == 2})
            if found:
                caps[q] = found
    assert len(caps) == 40, len(caps)
    return judged, caps


def heldout():
    judged, caps = heldout_labels()
    return {r: per_query(load_run(ROOT / "heldout" / "runs" / f"{r}.tsv"), judged, caps) for r, _ in SYSTEMS}


if __name__ == "__main__":
    queries, d = dev()
    h = heldout()
    lines = ["| System | " + " | ".join(f"Dev {m}" for m in METRICS) + " | " + " | ".join(f"HO {m}" for m in METRICS) + " |",
             "|---" * (1 + 2 * len(METRICS)) + "|"]
    for r, label in SYSTEMS:
        lines.append(f"| {label} | " + " | ".join(f(mean(d[r], m)) for m in METRICS) + " | "
                     + " | ".join(f(mean(h[r], m)) for m in METRICS) + " |")
    types = [("single", "single"), ("multi", "multi"), ("vague", "vague")]
    bytype = ["", "Development set by request type (single n = 10, multi n = 10, vague n = 5):", "",
              "| System | " + " | ".join(f"{m} {t}" for m in ["capR@5", "capR@10", "R@10"] for _, t in types) + " |",
              "|---" * 10 + "|"]
    for r, label in SYSTEMS:
        cells = []
        for m in ["capR@5", "capR@10", "R@10"]:
            for t, _ in types:
                qs = [q for q in d[r] if queries[q]["type"] == t]
                cells.append(f(mean(d[r], m, qs), 2))
        bytype.append(f"| {label} | " + " | ".join(cells) + " |")
    (ROOT / "results" / "appendix_table.md").write_text("\n".join(lines + bytype) + "\n", encoding="utf-8")
    print("\n".join(lines + bytype))

    rep = ["Tool-name splitting ablation (grade contract B+ a): bm25_nosplit vs bm25_base, capability recall@10"]
    for name, rows in [("development", d), ("held-out", h)]:
        qs = sorted(rows["bm25_base"])
        a = np.array([rows["bm25_nosplit"][q]["capR@10"] for q in qs])
        b = np.array([rows["bm25_base"][q]["capR@10"] for q in qs])
        rep.append(f"  {name}: nosplit {a.mean():.3f}  split (baseline) {b.mean():.3f}  diff {b.mean() - a.mean():+.3f}"
                   f"  better/worse with split {(b > a).sum()}/{(b < a).sum()}  p={perm_test(b, a):.4f}"
                   f"  nosplit judged@10 {mean(rows['bm25_nosplit'], 'judged@10'):.3f}")
    (ROOT / "results" / "name_split.txt").write_text("\n".join(rep) + "\n", encoding="utf-8")
    print("\n".join(rep))
