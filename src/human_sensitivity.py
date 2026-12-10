"""Sensitivity of the held-out primaries to Hans's blind labels (added 2026-12-09, after all results).

Replaces the final LLM label with Hans's label on the 100 sampled (request, tool) pairs
(heldout/data/human_sheet.csv + human_key.tsv), recomputes capability recall@10 and reruns the
paired randomization tests. Also lists every row where Hans and the final label disagree.

Usage: python src/human_sensitivity.py   -> results/human_sensitivity.txt
"""
import csv
import pathlib
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from appendix_table import heldout_labels, per_query  # noqa: E402
from evaluate import load_run  # noqa: E402
from significance import perm_test  # noqa: E402

D = ROOT / "heldout" / "data"
key = {int(r): (q, t) for r, q, t, _ in (l.rstrip("\n").split("\t") for l in (D / "human_key.tsv").open(encoding="utf-8"))}
sheet = {int(r["row"]): r for r in csv.DictReader((D / "human_sheet.csv").open(encoding="utf-8-sig")) if r["row"].strip()}
judged, caps = heldout_labels()
human = {key[i]: (int(r["your_rel"]), r["your_cap"].strip() if r["your_rel"] != "0" else "-") for i, r in sheet.items()}

out = ["Rows where Hans and the final LLM label differ (row, request, server/tool: final -> Hans):"]
for i in sorted(sheet):
    q, t = key[i]
    old, new = judged[q][t], human[(q, t)]
    if old[0] != new[0] or (old[0] == 2 and old[1] != new[1]):
        out.append(f"  {i:3d} {q} {sheet[i]['server']}/{sheet[i]['tool']}: {old[0]} {old[1]} -> {new[0]} {new[1]}")

alt = {q: dict(v) for q, v in judged.items()}
for (q, t), v in human.items():
    alt[q][t] = v
caps_alt = dict(caps)
for q in alt:  # no-tool requests: Hans's 2s would make them answerable
    if q not in caps and any(r == 2 for r, _ in alt[q].values()):
        caps_alt[q] = sorted({c for r, c in alt[q].values() if r == 2})
        out.append(f"  note: {q} becomes answerable under Hans's labels (abilities {caps_alt[q]})")

runs = ["hybrid", "decomp_hybrid_blind", "decomp_whole_blind", "concat_hybrid_blind", "bm25_base"]
for name, J, C in [("final LLM labels", judged, caps), ("Hans's labels on the 100 rows", alt, caps_alt)]:
    s = {r: per_query(load_run(ROOT / "heldout" / "runs" / f"{r}.tsv"), J, C) for r in runs}
    qs = sorted(C)
    v = {r: np.array([s[r][q]["capR@10"] for q in qs]) for r in runs}
    out.append(f"\n{name} (n = {len(qs)} answerable): " + ", ".join(f"{r} {v[r].mean():.3f}" for r in runs))
    for a, b in [("decomp_hybrid_blind", "hybrid"), ("decomp_whole_blind", "hybrid"), ("concat_hybrid_blind", "decomp_hybrid_blind")]:
        d = v[a] - v[b]
        out.append(f"  {a} - {b}: {d.mean():+.3f}  better/worse {(d > 0).sum()}/{(d < 0).sum()}  p={perm_test(v[a], v[b]):.4f}")
text = "\n".join(out)
(ROOT / "results" / "human_sensitivity.txt").write_text(text + "\n", encoding="utf-8")
print(text)
