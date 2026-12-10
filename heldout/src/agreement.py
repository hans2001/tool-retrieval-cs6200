"""Agreement between Claude's draft labels and Hans's checked labels (report section 2.4).

Reads data/pool_round{2,3,4,5}_REVIEW.tsv. Fill the `hans_rel` column with 0 / 1 / 2, or e.g. `2:C2`
to also change the ability; leave it empty for rows you did not check.

Why kappa and not just "% agreement": about 80% of the drafts are 0, so two labellers who both
say 0 most of the time agree a lot by chance. Cohen's kappa = (p_o - p_e) / (1 - p_e) subtracts
that chance agreement p_e (lecture 11, inter-annotator agreement).

Sampling: if you check EVERY non-zero draft but only a random sample of the zero drafts, the checked
set over-represents non-zero labels. The "population-weighted" numbers re-weight each checked row by
(rows in its stratum) / (checked rows in its stratum), strata = draft 0 vs draft > 0, so they estimate
agreement over all 1,125 drafts. Report those; the unweighted ones describe only the checked rows.

Usage:
  python src/agreement.py                       # agreement report
  python src/agreement.py --changed             # also list every row where you changed the draft
  python src/agreement.py --write data/qrels_checked.tsv
        # qrels_draft.tsv with your labels replacing the drafts you checked (evaluate on this file)
  --dir PATH   read the REVIEW sheets from another folder (used for testing)
"""
import collections
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
LEVELS = [0, 1, 2]


def read_sheets(folder):
    rows = []
    for path in sorted(pathlib.Path(folder).glob("pool_round*_REVIEW.tsv")):
        lines = path.read_text(encoding="utf-8").splitlines()
        head = lines[0].split("\t")
        col = {h: i for i, h in enumerate(head)}
        for line in lines[1:]:
            f = line.split("\t")
            f += [""] * (len(head) - len(f))
            h = f[col["hans_rel"]].strip()
            hans_rel, hans_cap = None, None
            if h:
                rel, _, cap = h.partition(":")
                if rel not in {"0", "1", "2"}:
                    raise SystemExit(f"{path.name}: bad hans_rel {h!r} for {f[col['qid']]} {f[col['tool_id']]}")
                hans_rel, hans_cap = int(rel), (cap.strip() or None)
            rows.append({"round": path.stem.split("_")[1], "qid": f[col["qid"]], "tool_id": f[col["tool_id"]],
                         "tool": f"{f[col['server']]}: {f[col['tool']]}", "draft": int(f[col["draft_rel"]]),
                         "cap": f[col["cap"]], "hans": hans_rel, "hans_cap": hans_cap})
    return rows


def kappa(pairs, weights=None, levels=LEVELS, weighted_by=None):
    """Cohen's kappa over (a, b) pairs; weighted_by gives a weight per pair (population weighting).
    weights='linear' gives linearly weighted kappa for the ordinal 0/1/2 scale."""
    w = weighted_by or [1.0] * len(pairs)
    n = sum(w)
    if n == 0:
        return float("nan"), float("nan"), float("nan")
    m = collections.defaultdict(float)
    for (a, b), wi in zip(pairs, w):
        m[a, b] += wi
    k = len(levels)
    agree = (lambda i, j: 1 - abs(i - j) / (k - 1)) if weights == "linear" else (lambda i, j: float(i == j))
    row = {a: sum(m[a, b] for b in levels) / n for a in levels}
    col = {b: sum(m[a, b] for a in levels) / n for b in levels}
    po = sum(agree(i, j) * m[a, b] / n for i, a in enumerate(levels) for j, b in enumerate(levels))
    pe = sum(agree(i, j) * row[a] * col[b] for i, a in enumerate(levels) for j, b in enumerate(levels))
    return po, pe, ((po - pe) / (1 - pe) if pe < 1 else float("nan"))


def report(rows, show_changed=False):
    checked = [r for r in rows if r["hans"] is not None]
    print(f"draft labels: {len(rows)}   checked by Hans: {len(checked)}")
    if not checked:
        print("nothing checked yet: fill the hans_rel column in data/pool_round*_REVIEW.tsv")
        return
    stratum = lambda r: "draft0" if r["draft"] == 0 else "draft>0"
    pop = collections.Counter(stratum(r) for r in rows)
    got = collections.Counter(stratum(r) for r in checked)
    for s in ["draft>0", "draft0"]:
        print(f"  {s:8s} checked {got[s]:4d} / {pop[s]:4d}")
    wts = [pop[stratum(r)] / got[stratum(r)] for r in checked]

    def line(name, f, levels=LEVELS, weights=None):
        pairs = [(f(r["draft"]), f(r["hans"])) for r in checked]
        for tag, wb in [("checked rows", None), ("population-weighted", wts)]:
            po, pe, k = kappa(pairs, weights, levels, wb)
            print(f"  {name:34s} {tag:20s} agreement {po:.3f}  chance {pe:.3f}  kappa {k:.3f}")

    print("\nDraft (Claude) vs checked (Hans):")
    line("0/1/2, unweighted", lambda x: x)
    line("0/1/2, linear-weighted (ordinal)", lambda x: x, weights="linear")
    line("needed? (2 vs 0/1)", lambda x: int(x == 2), [0, 1])
    line("useful? (1/2 vs 0)", lambda x: int(x > 0), [0, 1])

    cm = collections.Counter((r["draft"], r["hans"]) for r in checked)
    print("\nConfusion (rows = draft, cols = Hans), checked rows:")
    print("        " + "".join(f"H={b:<6d}" for b in LEVELS))
    for a in LEVELS:
        print(f"  D={a}   " + "".join(f"{cm[a, b]:<8d}" for b in LEVELS))
    cap_changes = [r for r in checked if r["hans_cap"] and r["hans_cap"] != r["cap"]]
    print(f"\nability changed on {len(cap_changes)} rows")
    by_round = collections.defaultdict(list)
    for r in checked:
        by_round[r["round"]].append(r)
    print("by round (checked rows):", "  ".join(
        f"{k}: {sum(r['draft'] == r['hans'] for r in v)}/{len(v)} same" for k, v in sorted(by_round.items())))
    if show_changed:
        print("\nChanged rows:")
        for r in checked:
            if r["draft"] != r["hans"] or (r["hans_cap"] and r["hans_cap"] != r["cap"]):
                print(f"  {r['round']} {r['qid']} {r['tool'][:50]:50s} draft {r['draft']}{'' if r['cap'] == '-' else ':' + r['cap']}"
                      f" -> hans {r['hans']}{':' + r['hans_cap'] if r['hans_cap'] else ''}")


def write_checked(rows, out):
    """qrels_draft.tsv with every checked row replaced by Hans's label."""
    from evaluate import load_queries
    caps = {q: v["caps"] for q, v in load_queries().items()}
    fix = {}
    for r in rows:
        if r["hans"] is None:
            continue
        cap = r["hans_cap"] or (r["cap"] if r["cap"] != "-" else None)
        if r["hans"] > 0 and cap is None:
            if len(caps[r["qid"]]) == 1:
                cap = caps[r["qid"]][0]
            else:
                raise SystemExit(f"{r['qid']} {r['tool']}: you gave {r['hans']} but no ability; write e.g. {r['hans']}:C1")
        fix[r["qid"], r["tool_id"]] = (r["hans"], cap if r["hans"] > 0 else "-")
    src = (ROOT / "data" / "qrels_draft.tsv").read_text(encoding="utf-8").splitlines()
    n = 0
    with open(out, "w", encoding="utf-8") as f:
        f.write("# qid\ttool_id\trel\tcap  (qrels_draft.tsv with Hans's checked labels applied by src/agreement.py)\n")
        for line in src:
            if line.startswith("#") or not line.strip():
                continue
            q, t, rel, cap = line.split("\t")
            if (q, t) in fix:
                rel, cap = map(str, fix[q, t]); n += 1
            f.write(f"{q}\t{t}\t{rel}\t{cap}\n")
    print(f"wrote {out}: {n} labels replaced by Hans's")


def main(args):
    folder = ROOT / "data"
    if "--dir" in args:
        i = args.index("--dir"); folder = pathlib.Path(args[i + 1]); del args[i:i + 2]
    rows = read_sheets(folder)
    report(rows, "--changed" in args)
    if "--write" in args:
        write_checked(rows, args[args.index("--write") + 1])


if __name__ == "__main__":
    main(sys.argv[1:])
