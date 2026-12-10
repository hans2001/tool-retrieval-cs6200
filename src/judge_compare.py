"""Second-judge check of the draft labels (report 2.4) + sensitivity of the main result to the labels.

Judge 1 = data/qrels_draft.tsv (drafted by the main model, checked in round 1 by Hans).
Judge 2 = data/judge2/labels_{A,B}.tsv (Claude Sonnet, fresh context, saw only request + narrative +
abilities + tool text; never saw judge 1's labels), produced from data/judge2/input_{A,B}.md.

Prints Cohen's kappa (lecture 11) between the judges, then re-scores every run under four label sets:
  draft    judge 1                         judge2   judge 2
  strict   needed only if BOTH say 2        lenient  needed if EITHER says 2
and the paired test of the main comparisons under each. Writes data/judge2/qrels_{judge2,strict,lenient}.tsv
and data/judge2/DISAGREE_decisive.md = rows in the top 10 of hybrid / split / split+whole where the judges
disagree on "needed?" or on the ability (these are the rows a human should look at).

Usage: python src/judge_compare.py
"""
import collections
import json
import pathlib

import numpy as np

from agreement import kappa
from evaluate import load_qrels, load_queries, load_run, per_query
from significance import perm_test

ROOT = pathlib.Path(__file__).resolve().parent.parent
J = ROOT / "data" / "judge2"
RUNS = ["bm25_base", "bm25_stem", "bm25_stem_srv", "bm25_srv_cap", "dense", "dense_srv", "hybrid", "hybrid_cap",
        "bm25_thes", "bm25_rm3", "decomp_bm25_blind", "decomp_hybrid_blind", "decomp_whole_blind"]
DECISIVE = ["hybrid", "decomp_hybrid_blind", "decomp_whole_blind"]


def load_j2():
    out = {}
    for f in sorted(J.glob("labels_*.tsv")):
        for line in f.open(encoding="utf-8"):
            p = line.rstrip("\n").split("\t")
            if len(p) >= 3 and p[2].strip() in {"0", "1", "2"}:
                out[p[0].strip(), p[1].strip()] = (int(p[2]), (p[3].strip() if len(p) > 3 else "-") or "-")
    return out


def write_qrels(name, lab):
    path = J / f"qrels_{name}.tsv"
    with path.open("w", encoding="utf-8") as f:
        f.write(f"# qid\ttool_id\trel\tcap  ({name} labels, src/judge_compare.py)\n")
        for (q, t), (r, c) in sorted(lab.items()):
            f.write(f"{q}\t{t}\t{r}\t{c if r > 0 else '-'}\n")
    return path


def main():
    queries = load_queries()
    d1 = {(q, t): v for q, d in load_qrels(ROOT / "data" / "qrels_draft.tsv").items() for t, v in d.items()}
    d2 = load_j2()
    both = sorted(set(d1) & set(d2))
    print(f"judge 1 labels {len(d1)}, judge 2 labels {len(d2)}, overlap {len(both)}, "
          f"missing in judge 2 {len(set(d1) - set(d2))}")
    pairs = [(d1[k][0], d2[k][0]) for k in both]
    for name, f, lv in [("0/1/2", lambda x: x, [0, 1, 2]), ("needed? (2 vs 0/1)", lambda x: int(x == 2), [0, 1]),
                        ("useful? (1/2 vs 0)", lambda x: int(x > 0), [0, 1])]:
        po, pe, k = kappa([(f(a), f(b)) for a, b in pairs], levels=lv)
        print(f"  {name:20s} agreement {po:.3f}  chance {pe:.3f}  kappa {k:.3f}")
    po, pe, k = kappa(pairs, weights="linear")
    print(f"  {'0/1/2 linear-weighted':20s} agreement {po:.3f}  chance {pe:.3f}  kappa {k:.3f}")
    cm = collections.Counter(pairs)
    print("  confusion (rows judge 1, cols judge 2):", "  ".join(f"{a}->{b}:{cm[a, b]}" for a in range(3) for b in range(3)))
    b2 = [k for k in both if d1[k][0] == 2 and d2[k][0] == 2]
    print(f"  both say 2: {len(b2)}; same ability on {sum(d1[k][1] == d2[k][1] for k in b2)}")

    # label sets for sensitivity
    sets = {"draft": d1, "judge2": {k: d2.get(k, (0, "-")) for k in d1}}
    sets["strict"] = {k: (2, d1[k][1]) if d1[k][0] == 2 and sets["judge2"][k][0] == 2 and d1[k][1] == sets["judge2"][k][1]
                      else (min(d1[k][0], 1), "-") for k in d1}
    sets["lenient"] = {k: (2, d1[k][1]) if d1[k][0] == 2 else (2, sets["judge2"][k][1]) if sets["judge2"][k][0] == 2
                       else (max(d1[k][0], sets["judge2"][k][0]), "-") for k in d1}
    runs = {r: load_run(ROOT / "runs" / f"{r}.tsv") for r in RUNS}
    qids = list(queries)
    table, tests = {}, []
    for name, lab in sets.items():
        path = write_qrels(name, lab) if name != "draft" else ROOT / "data" / "qrels_draft.tsv"
        qr = load_qrels(path)
        sc = {r: np.array([per_query(runs[r], queries, qr)[q]["capR@10"] for q in qids]) for r in RUNS}
        table[name] = {r: sc[r].mean() for r in RUNS}
        for a, b in [("decomp_hybrid_blind", "bm25_base"), ("decomp_hybrid_blind", "hybrid"), ("decomp_whole_blind", "hybrid"),
                     ("bm25_stem_srv", "bm25_base"), ("hybrid", "bm25_base")]:
            d = sc[a] - sc[b]
            tests.append((name, a, b, d.mean(), (d > 0).sum(), (d < 0).sum(), perm_test(sc[a], sc[b])))
    print("\ncapR@10 (25 queries) under each label set:")
    print(f"  {'run':22s}" + "".join(f"{n:>9s}" for n in sets))
    for r in RUNS:
        print(f"  {r:22s}" + "".join(f"{table[n][r]:9.2f}" for n in sets))
    print("\npaired tests (diff, wins/losses, p):")
    for name, a, b, m, w, l, p in tests:
        print(f"  {name:8s} {a:20s} vs {b:14s} {m:+.2f}  {w}/{l}  p={p:.4f}")

    # decisive disagreements for the human
    corpus = {json.loads(l)["id"]: json.loads(l) for l in (ROOT / "data" / "corpus.jsonl").open(encoding="utf-8")}
    top = collections.defaultdict(dict)
    for r in DECISIVE:
        for q in qids:
            for i, t in enumerate(runs[r][q][:10]):
                top[q].setdefault(t, []).append(f"{r.replace('decomp_', '').replace('_blind', '')}#{i + 1}")
    rows = []
    for q in qids:
        for t, where in top[q].items():
            a, b = d1.get((q, t), (0, "-")), d2.get((q, t), (0, "-"))
            needed_differs = (a[0] == 2) != (b[0] == 2)
            cap_differs = a[0] == 2 and b[0] == 2 and a[1] != b[1]
            if needed_differs or cap_differs:
                rows.append((q, t, a, b, where))
    out = [f"# Decisive disagreements ({len(rows)} rows)",
           "Rows in the top 10 of hybrid / split / split+whole where judge 1 (draft) and judge 2 disagree on whether the tool",
           "is NEEDED (label 2) or on which ability it covers. Your call: write 0 / 1 / 2 (and the ability, e.g. 2:C2).\n"]
    for q in qids:
        qr = [r for r in rows if r[0] == q]
        if not qr:
            continue
        out.append(f"## {q} ({queries[q]['type']}): \"{queries[q]['text']}\"  abilities {';'.join(queries[q]['caps'])}")
        for _, t, a, b, where in qr:
            d = corpus[t]
            out.append(f"- `{t}` **{d['server']}: {d['tool']}**: {d['description'][:220]}  \n"
                       f"  judge 1: {a[0]}{'' if a[1] == '-' else ':' + a[1]} · judge 2: {b[0]}{'' if b[1] == '-' else ':' + b[1]} · in {', '.join(where)}")
        out.append("")
    (J / "DISAGREE_decisive.md").write_text("\n".join(out), encoding="utf-8")
    print(f"\n{len(rows)} decisive disagreements -> data/judge2/DISAGREE_decisive.md")


if __name__ == "__main__":
    main()
