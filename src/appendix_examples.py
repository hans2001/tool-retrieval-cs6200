"""Appendix D: for every request, its narrative, needed abilities and judged example tools
(needed = 2, partial = 1, not relevant = 0), as the final-report spec asks ("for each query, include
relevant and non-relevant results").

Picks, per request: one needed tool per ability (up to 3), one partial tool, and the two highest-ranked
BM25 tools judged not relevant (the instructive negatives: retrieved but useless). All labels are the
final label sets used in the report (dev: data/qrels_draft.tsv; held-out: final rule, see appendix_table.py).

The report prints only SAMPLE (10 representative requests); all 75 are in results/appendix_examples.md.

Usage: python src/appendix_examples.py   -> results/appendix_examples.md (all 75), results/appendix_examples_sample.md (report Appendix D)
"""
import csv
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from appendix_table import heldout_labels  # noqa: E402
from evaluate import load_qrels, load_queries, load_run  # noqa: E402

# Until the blind human labelling was finished (2026-12-09), pairs in its sample were hidden here to avoid leaking
# labels. It is finished, so nothing is hidden now.
HIDE_PAIRS = set()
# single / multi / vague development requests, and held-out requests with 0, 1, 2, 3 and 5 abilities
SAMPLE = ["Q01", "Q03", "Q07", "Q22", "Q23", "H01", "H12", "H29", "H33", "H46"]
HIDE = set()
TOOLS = {d["id"]: d for d in map(json.loads, (ROOT / "data" / "corpus.jsonl").open(encoding="utf-8"))}


def tool(tid, cap=None, n=70):
    d = TOOLS[tid]
    desc = " ".join(d["description"].split())
    desc = desc if len(desc) <= n else desc[:n].rsplit(" ", 1)[0] + "…"
    return f"{d['server']}: `{d['tool']}` (\"{desc}\")" + (f" [{cap}]" if cap and cap != "-" else "")


def examples(judged, bm25_top):
    judged = {t: v for t, v in judged.items() if t not in HIDE}
    need, seen = [], set()
    for tid, (r, c) in sorted(judged.items()):
        if r == 2 and c not in seen and len(need) < 3:
            need.append(tool(tid, c)); seen.add(c)
    part = [tool(t, c) for t, (r, c) in sorted(judged.items()) if r == 1][:1]
    neg = [tool(t) for t in bm25_top if t in judged and judged[t][0] == 0][:2]
    return need, part, neg


def block(qid, head, abil, narr, judged, bm25_top):
    global HIDE
    names = {(TOOLS[t]["server"], TOOLS[t]["tool"]) for q, t in HIDE_PAIRS if q == qid}
    HIDE = {t for t, d in TOOLS.items() if (d["server"], d["tool"]) in names}   # also same-named siblings
    need, part, neg = examples(judged, bm25_top)
    lines = [f"**{qid}** {head}  ", f"*Abilities:* {abil}  ", f"*Narrative:* {narr}  "]
    lines.append("*Needed (2):* " + ("; ".join(need) if need else "none (no tool in the catalogue can serve it)") + "  ")
    if part:
        lines.append("*Partial (1):* " + "; ".join(part) + "  ")
    lines.append("*Not relevant (0), ranked high by BM25:* " + ("; ".join(neg) if neg else "-"))
    return "\n".join(lines)


ABIL = {}


def dev_narratives():
    out = {}
    for f in ["input_A.md", "input_B.md"]:
        qid = None
        for line in (ROOT / "data" / "judge2" / f).open(encoding="utf-8"):
            m = re.match(r"## (Q\d+)", line)
            if m:
                qid = m.group(1)
            elif line.startswith("Narrative:") and qid:
                out[qid] = line[len("Narrative:"):].strip()
            elif line.startswith("Abilities:") and qid:
                ABIL[qid] = line[len("Abilities:"):].strip()
    return out


def main():
    out, blocks = [], {}
    queries, qrels, narr = load_queries(), load_qrels(ROOT / "data" / "qrels_draft.tsv"), dev_narratives()
    bm = load_run(ROOT / "runs" / "bm25_base.tsv")
    out.append("### D.1 Development requests (25)\n")
    for q, v in queries.items():
        caps = ABIL.get(q, "; ".join(v["caps"]))
        blocks[q] = block(q, f"({v['type']}) {v['text']}", caps, narr.get(q, "-"), qrels[q], bm.get(q, [])) + "\n"
        out.append(blocks[q])
    judged, _ = heldout_labels()
    raw = list(csv.DictReader((ROOT / "heldout" / "data" / "queries_raw.tsv").open(encoding="utf-8"), delimiter="\t"))
    hbm = load_run(ROOT / "heldout" / "runs" / "bm25_base.tsv")
    out.append("### D.2 Held-out requests (50)\n")
    for r in raw:
        n = int(r["n_abilities"])
        abil = r["abilities"] if n else "none (NO-TOOL CHECK)"
        blocks[r["hid"]] = block(r["hid"], f"({n} abilities) {r['text']}", abil, r["narrative"], judged.get(r["hid"], {}),
                                 hbm.get(r["hid"], [])) + "\n"
        out.append(blocks[r["hid"]])
    (ROOT / "results" / "appendix_examples.md").write_text("\n".join(out), encoding="utf-8")
    sample = ["### D.1 Development requests (5 of 25)\n"] + [blocks[q] for q in SAMPLE if q.startswith("Q")] \
        + ["### D.2 Held-out requests (5 of 50)\n"] + [blocks[q] for q in SAMPLE if q.startswith("H")]
    (ROOT / "results" / "appendix_examples_sample.md").write_text("\n".join(sample), encoding="utf-8")
    print("wrote results/appendix_examples.md", len(out) - 2, "requests; appendix_examples_sample.md", len(SAMPLE))


if __name__ == "__main__":
    main()
