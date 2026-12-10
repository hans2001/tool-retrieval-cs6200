"""Human check of the LLM labels on a random sample (added 2026-12-09, after all results).

make:  draws a stratified random sample of held-out pool rows (seed 0): 40 rows whose final label is 2,
       30 whose final label is 1, 30 whose final label is 0. Writes
         data/human_sheet.csv   what Hans sees: request, abilities, narrative, tool text; NO labels.
                                Hans fills the columns your_rel (0/1/2) and your_cap (C1, C2, ... for 1 or 2)
         data/human_key.tsv     row -> qid, tool, stratum (do not open before labelling)
score: compares Hans's labels with the final LLM label and with each judge. Because the sample over-represents
       2s, agreement is reported per stratum and as a kappa re-weighted to the pool's real label shares
       (each row weighted by pool share of its stratum / sample share).

Usage (from heldout/): python src/human_sample.py make | score   -> score writes results/human_check.txt
"""
import collections
import csv
import json
import pathlib
import random
import re
import sys

import numpy as np

import analyze_heldout as ah

ROOT = pathlib.Path(__file__).resolve().parent.parent
D = ROOT / "data"
SIZES = {2: 40, 1: 30, 0: 30}
RULE_A = ('Rule for 2 vs 1: if the request names a product ("postgres", "slack"), a tool for that product is 2, and a tool that '
          'works only under a condition the request does not state is 1 (a specific host, a third-party connector, or an ID '
          'or template the user did not give). If the request names no product, any tool that can do the ability is 2.')


def labels():
    A, B = ah.read_labels("labelsA"), ah.read_labels("labelsB")
    keys = sorted(set(A) | set(B))

    def final(k):  # same rule as analyze_heldout.py (no adjudication file)
        a, b = A.get(k, (0, "-")), B.get(k, (0, "-"))
        if (a[0] == 2) == (b[0] == 2) and (a[0] != 2 or a[1] == b[1]):
            return (2, a[1]) if a[0] == 2 else (min(a[0], b[0]), "-")
        return (min(a[0], 1), "-")
    return A, B, {k: final(k) for k in keys}


def headers():
    out = {}
    for f in sorted(D.glob("judge_in_*.md")):
        for b in re.split(r"\n(?=## )", f.read_text(encoding="utf-8"))[1:]:
            lines = b.splitlines()
            qid = lines[0].split()[1].rstrip(":")
            req = lines[0].split(":", 1)[1].strip().strip('"')
            ab = next((l[len("Abilities:"):].strip() for l in lines if l.startswith("Abilities:")), "")
            nar = next((l[len("Narrative:"):].strip() for l in lines if l.startswith("Narrative:")), "")
            out[qid] = (req, ab, nar)
    return out


def make():
    _, _, F = labels()
    corpus = {json.loads(l)["id"]: json.loads(l) for l in (D / "corpus.jsonl").open(encoding="utf-8")}
    heads, rng = headers(), random.Random(0)
    rows = []
    for s, n in SIZES.items():
        rows += [(k, s) for k in rng.sample(sorted(k for k, v in F.items() if v[0] == s), n)]
    rng.shuffle(rows)
    with (D / "human_sheet.csv").open("w", encoding="utf-8-sig", newline="") as f, \
         (D / "human_key.tsv").open("w", encoding="utf-8") as g:
        w = csv.writer(f)
        w.writerow(["row", "request_id", "request", "abilities", "narrative", "tool_id", "server", "tool",
                    "description", "parameters", "your_rel", "your_cap"])
        w.writerow(["", "", "RULES: 2 = needed (this tool can do one listed ability for this request); 1 = related / partial "
                    "substitute; 0 = not useful. your_cap = the ability (C1, C2...) for 1 or 2, '-' for 0. NO-TOOL CHECK "
                    "requests: treat the need as C1, give 2 only if the tool really can do it. " + RULE_A] + [""] * 10)
        for i, ((q, t), s) in enumerate(rows, 1):
            d, (req, ab, nar) = corpus[t], heads[q]
            ps = "; ".join(f"{k}: {v}" for k, v in (d.get("parameters") or {}).items()) or "-"
            w.writerow([i, q, req, ab, nar, t, d["server"], d["tool"], d["description"], ps, "", ""])
            g.write(f"{i}\t{q}\t{t}\t{s}\n")
    print(f"wrote {len(rows)} rows -> {D / 'human_sheet.csv'} (key: {D / 'human_key.tsv'})")


def wkappa(pairs, weights, levels):
    """Cohen's kappa from a weighted confusion matrix."""
    m = np.zeros((len(levels), len(levels)))
    for (a, b), w in zip(pairs, weights):
        m[levels.index(a), levels.index(b)] += w
    m /= m.sum()
    po, pe = np.trace(m), (m.sum(1) * m.sum(0)).sum()
    return po, pe, (po - pe) / (1 - pe)


def score():
    A, B, F = labels()
    key = {int(r): (q, t, int(s)) for r, q, t, s in (l.rstrip("\n").split("\t") for l in (D / "human_key.tsv").open(encoding="utf-8"))}
    human = {}
    for r in csv.DictReader((D / "human_sheet.csv").open(encoding="utf-8-sig")):
        if r["row"].strip() and r["your_rel"].strip() in {"0", "1", "2"}:
            human[int(r["row"])] = (int(r["your_rel"]), (r["your_cap"] or "-").strip())
    rows = sorted(human)
    pool = collections.Counter(v[0] for v in F.values())
    wt = {s: pool[s] / sum(pool.values()) / (SIZES[s] / sum(SIZES.values())) for s in SIZES}
    out = [f"Human check: {len(rows)} of {len(key)} sample rows labelled by Hans (blind to the LLM labels)",
           f"pool label shares used for re-weighting: {dict(pool)}"]
    out.append("\nper stratum (final LLM label -> Hans's label):")
    for s in [2, 1, 0]:
        h = collections.Counter(human[r][0] for r in rows if key[r][2] == s)
        out.append(f"  final {s}: n={sum(h.values()):2d}  Hans 2/1/0 = {h[2]}/{h[1]}/{h[0]}")
    for name, L in [("final", F), ("judge A", A), ("judge B", B)]:
        llm = [L.get(key[r][:2], (0, "-"))[0] for r in rows]
        hu = [human[r][0] for r in rows]
        w = [wt[key[r][2]] for r in rows]
        po, pe, k = wkappa([(int(x == 2), int(y == 2)) for x, y in zip(hu, llm)], w, [0, 1])
        po3, pe3, k3 = wkappa(list(zip(hu, llm)), w, [0, 1, 2])
        out.append(f"\nHans vs {name}: needed? agreement {po:.3f} chance {pe:.3f} kappa {k:.3f}; "
                   f"0/1/2 agreement {po3:.3f} kappa {k3:.3f}  (re-weighted to the pool)")
    both2 = [r for r in rows if human[r][0] == 2 and F[key[r][:2]][0] == 2]
    same = sum(human[r][1] == F[key[r][:2]][1] for r in both2)
    out.append(f"\nability match where both say 2: {same}/{len(both2)}")
    text = "\n".join(out)
    (ROOT / "results" / "human_check.txt").write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    {"make": make, "score": score}[sys.argv[1]]()
