"""One table: split (decomp_hybrid) and split+whole (decomp_whole) vs hybrid on every collection we have.

Every number is parsed from a results file (nothing typed in by hand):
  MCP dev      results/judge2.txt (capR@10, 25 queries, "draft" label column and "draft" paired tests),
               overlap from results/toollens_analysis.txt
  MCP held-out heldout/results/heldout.txt ([final] primary comparisons, table "all"); overlap computed here with
               the same measure (needed tools = final label 2: both judges say needed and agree on the ability;
               40 answerable requests; tool text = corpus `text` field, as on MCP dev)
  ToolLens     results/toollens.txt, overlap results/toollens_analysis.txt
  new sets     results/external_<name>.txt (src/external_eval.py)
Metric: capability recall@10 on MCP (our ability labels), tool R@10 on the external sets (each needed tool = one ability).
Prediction rule P1 (external/DESIGN_more_datasets.md): overlap >= 0.272 -> split hurts; P2: rho(overlap, gain) < 0.

Usage: python src/external_summary.py -> results/external_summary.txt
"""
import json
import pathlib
import re

import numpy as np

from toollens_analysis import overlap

ROOT = pathlib.Path(__file__).resolve().parent.parent
R = ROOT / "results"
NEW = ["toolbench", "ultratool", "reversechain"]
TL_OV = 0.272


def grab(path, pattern, group=1):
    m = re.search(pattern, path.read_text(encoding="utf-8"), re.M)
    if not m:
        raise ValueError(f"{pattern!r} not found in {path}")
    return m.group(group)


def heldout_overlap():
    H = ROOT / "heldout" / "data"
    labs = {}
    for who in "AB":
        for f in sorted(H.glob(f"labels{who}_*.tsv")):
            for line in f.open(encoding="utf-8"):
                p = [x.strip() for x in line.rstrip("\n").split("\t")]
                if len(p) >= 3 and p[2] in {"0", "1", "2"}:
                    labs.setdefault((p[0], p[1]), {})[who] = (int(p[2]), p[3] if len(p) > 3 and p[2] != "0" else "-")
    need = {}
    for (q, t), v in labs.items():
        a, b = v.get("A", (0, "-")), v.get("B", (0, "-"))
        if a[0] == 2 and b[0] == 2 and a[1] == b[1]:          # analyze_heldout.final(): agreed "needed" (no adjudication file)
            need.setdefault(q, []).append(t)
    text = {d["id"]: d["text"] for d in map(json.loads, (H / "corpus.jsonl").open(encoding="utf-8"))}
    qtext = {}
    for line in list((H / "queries_raw.tsv").open(encoding="utf-8"))[1:]:
        p = line.rstrip("\n").split("\t")
        qtext[p[0]] = p[5]
    ov = [overlap(qtext[q], [text[t] for t in ts]) for q, ts in need.items()]
    return float(np.mean(ov)), len(ov)


def main():
    rows = []
    j2, ta = R / "judge2.txt", R / "toollens_analysis.txt"
    cap = lambda run: float(grab(j2, rf"^\s+{run}\s+(\S+)\s+\S+\s+\S+\s+\S+\s*$"))   # "draft" column (= draft qrels)
    test = lambda a: grab(j2, rf"^\s*draft\s+{a}\s+vs hybrid\s+(\S+)\s+(\d+/\d+)\s+p=(\S+)", 0).split()
    dh, dw = test("decomp_hybrid_blind"), test("decomp_whole_blind")
    rows.append(("MCP dev (ours)", 25, "capR@10", cap("hybrid"), cap("decomp_hybrid_blind"), cap("decomp_whole_blind"),
                 dh[4], dh[5], dh[6][2:], dw[4], dw[5], dw[6][2:],
                 float(grab(ta, r"MCP development set.*\n\s*mean overlap (\S+);")), "-", "known"))
    hf = ROOT / "heldout" / "results" / "heldout.txt"
    hcol = lambda run: float(grab(hf, rf"^{run}\s+(\S+)\s"))
    block = hf.read_text(encoding="utf-8").split("[final] primary comparisons")[1]
    ht = lambda a: re.search(rf"{a}\s+vs hybrid\s+(\S+)\s+\[.*?\]\s+(\d+/\d+)\s+p=(\S+)", block).groups()
    hov, hn = heldout_overlap()
    rows.append(("MCP held-out (ours)", 40, "capR@10", hcol("hybrid"), hcol("decomp_hybrid_blind"), hcol("decomp_whole_blind"),
                 *ht("decomp_hybrid_blind"), *ht("decomp_whole_blind"), hov, "-", f"known (overlap n={hn})"))

    def ext(path, label, n_q, ov, rho="-", pred=None):
        s = path.read_text(encoding="utf-8")
        mean = lambda run: float(re.search(rf"^{run}\s+(\S+)\s", s, re.M).group(1))
        t = lambda a: re.search(rf"{a}\s+vs hybrid\s+R@10\s+(\S+)\s+CI \[.*?\]\s+W/L (\d+/\d+)\s+p (\S+)", s).groups()
        return (label, n_q, "R@10", mean("hybrid"), mean("decomp_hybrid"), mean("decomp_whole"), *t("decomp_hybrid"),
                *t("decomp_whole"), ov, rho, pred)
    rows.append(ext(R / "toollens.txt", "ToolLens", 300, float(grab(ta, r"ToolLens.*\n\s*mean overlap (\S+);")),
                    grab(ta, r"Spearman rho (\S+)") + " p=" + grab(ta, r"Spearman rho \S+ \(p = (\S+)\)"), "known"))
    for name in NEW:
        p = R / f"external_{name}.txt"
        ov = float(grab(p, r"^overlap: mean (\S+);"))
        rho = grab(p, r"Spearman rho (\S+) \(p = (\S+)\)", 0).split()[2] + " p=" + grab(p, r"Spearman rho \S+ \(p = (\S+)\)")
        n_q = int(grab(p, r"sample: (\d+) queries"))
        rows.append(ext(p, f"ToolRet/{name}", n_q, ov, rho, "hurt" if ov >= TL_OV else "help"))

    out = ["Split vs whole request across collections (hybrid = RRF(bm25, dense) on the whole request; split = decomp_hybrid;",
           "split+whole = decomp_whole). Paired randomization test p; W/L = requests better/worse than hybrid.",
           f"{'collection':22s} {'n':>4s} {'metric':8s} {'hybrid':>6s} {'split':>6s} {'spl+wh':>6s} "
           f"{'d split':>8s} {'W/L':>7s} {'p':>7s} {'d spl+wh':>8s} {'W/L':>7s} {'p':>7s} {'overlap':>7s}  rho(ov,gain)"]
    for r in rows:
        out.append(f"{r[0]:22s} {r[1]:4d} {r[2]:8s} {r[3]:6.3f} {r[4]:6.3f} {r[5]:6.3f} {r[6]:>8s} {r[7]:>7s} {r[8]:>7s} "
                   f"{r[9]:>8s} {r[10]:>7s} {r[11]:>7s} {r[12]:7.3f}  {r[13]}")
    out.append("\nPredictions fixed in external/DESIGN_more_datasets.md before running (P1: overlap >= 0.272 -> split hurts):")
    held = 0
    for r in rows[3:]:
        d, p = float(r[6]), float(r[8])
        sign_ok = (d < 0) == (r[14] == "hurt")
        held += sign_ok
        rho_v = float(r[13].split()[0])
        out.append(f"  {r[0]:22s} P1 predicted {r[14]}: observed d split {d:+.3f} (p {p:.4f}) -> "
                   f"{'HELD' if sign_ok else 'FAILED'}{' (supported, p<0.05)' if sign_ok and p < 0.05 else ''}; "
                   f"d split+whole {float(r[9]):+.3f} (p {float(r[11]):.4f}); "
                   f"P2 rho<0: {'HELD' if rho_v < 0 else 'FAILED'} (rho {r[13]})")
    out.append(f"  P1 held on {held}/{len(rows) - 3} new datasets. Bonferroni threshold for 3 datasets x 2 primary tests: 0.0083.")
    for r in rows[:2]:
        wrong = (r[12] >= TL_OV) == (float(r[6]) > 0)
        out.append(f"  Check on known sets: {r[0]} overlap {r[12]:.3f}, d split {r[6]} -> P1 would "
                   f"{'MISCLASSIFY it' if wrong else 'classify it correctly'}.")
    text = "\n".join(out)
    print(text)
    (R / "external_summary.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
