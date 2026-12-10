"""Judging sheets for the tools that only the concat control retrieves (added 2026-12-09).

The pools were built from the 13 systems, so tools that appear only in concat_hybrid_blind's top 10 are
unlabelled. This writes one sheet per collection in the same format the original judges saw (same rules,
same request headers with abilities and narrative, same tool lines), so the same judge models can label them
blind in a fresh context:
  data/concat_judge_in.md            development (judges: Opus = draft judge, Sonnet = second judge)
  heldout/data/concat_judge_in.md    held-out    (judge A = Sonnet, judge B = Opus)

Usage (from ir-project/): python src/concat_judge_prep.py
"""
import collections
import json
import pathlib
import random
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent


def tool_line(d):
    p = d.get("parameters") or {}
    ps = "; ".join(f"{k}: {v}" for k, v in p.items()) if p else "-"
    return f"- {d['id']} | {d['server']}: {d['tool']} | {d['description']} | params: {ps}"


def headers(files):
    """qid -> the '## qid ...' header block (header, Abilities, Narrative) from the original judging sheets."""
    out = {}
    for f in files:
        blocks = re.split(r"\n(?=## )", f.read_text(encoding="utf-8"))
        for b in blocks[1:]:
            qid = b.split()[1].rstrip(":")
            out[qid] = "\n".join(l for l in b.splitlines() if not l.startswith("- ")).strip()
    return out


def top10(path):
    run = collections.defaultdict(list)
    for line in path.open(encoding="utf-8"):
        q, r, t = line.split("\t")[:3]
        run[q].append((int(r), t))
    return {q: [t for _, t in sorted(v)[:10]] for q, v in run.items()}


def labelled_dev():
    s = set()
    for line in (ROOT / "data" / "qrels_draft.tsv").open(encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        q, t = line.split("\t")[:2]
        s.add((q, t))
    return s


def labelled_heldout():
    s = set()
    for f in (ROOT / "heldout" / "data").glob("labels[AB]_*.tsv"):
        for line in f.open(encoding="utf-8"):
            p = line.rstrip("\n").split("\t")
            if len(p) >= 3:
                s.add((p[0].strip(), p[1].strip()))
    return s


def write(base, rules, header_files, labelled, title):
    corpus = {json.loads(l)["id"]: json.loads(l) for l in (base / "data" / "corpus.jsonl").open(encoding="utf-8")}
    heads = headers(header_files)
    run = top10(base / "runs" / "concat_hybrid_blind.tsv")
    rng = random.Random(0)
    out, n = [rules, ""], 0
    for q in sorted(run):
        new = [t for t in run[q] if (q, t) not in labelled]
        if not new:
            continue
        rng.shuffle(new)
        out += ["", heads[q], ""] + [tool_line(corpus[t]) for t in new]
        n += len(new)
    (base / "data" / "concat_judge_in.md").write_text("\n".join(out) + "\n", encoding="utf-8")
    print(f"{title}: {n} unlabelled (request, tool) pairs -> {base / 'data' / 'concat_judge_in.md'}")


def rules_of(path):
    t = path.read_text(encoding="utf-8")
    return t[:t.index("\n## ")].strip()


if __name__ == "__main__":
    write(ROOT, rules_of(ROOT / "data" / "judge2" / "input_A.md"),
          [ROOT / "data" / "judge2" / "input_A.md", ROOT / "data" / "judge2" / "input_B.md"], labelled_dev(), "development")
    H = ROOT / "heldout"
    write(H, rules_of(H / "data" / "judge_in_0.md"), sorted((H / "data").glob("judge_in_*.md")), labelled_heldout(), "held-out")
