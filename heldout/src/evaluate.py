"""Evaluation for tool retrieval runs.

Metrics (per query, then averaged overall and by query type):
  capR@k  capability recall: share of the query's needed abilities that have
          at least one tool labelled 2 (needed) for that ability in the top k.
  R@10    plain recall: share of the query's label-2 tools found in the top 10.
  nDCG@10 graded gains (2 / 1 / 0); the ideal ranking uses all judged tools.
  judged@10  share of the top 10 that has any label at all. Unjudged tools
          count as 0, so a low judged@10 means the scores are a lower bound
          and the new tools should be added to the pool and labelled.

Usage: python src/evaluate.py [--qrels data/qrels_draft.tsv] runs/*.tsv
"""
import collections
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
QUERIES = ROOT / "data" / "queries.tsv"
QRELS = ROOT / "data" / "qrels.tsv"


def load_queries():
    out = {}
    for line in QUERIES.open(encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        qid, qtype, caps, text = line.rstrip("\n").split("\t")
        out[qid] = {"type": qtype, "caps": caps.split(";"), "text": text}
    return out


def load_qrels(path=QRELS):
    """qrels[qid][tool_id] = (rel, cap)"""
    q = collections.defaultdict(dict)
    for line in pathlib.Path(path).open(encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        qid, tid, rel, cap = line.rstrip("\n").split("\t")
        q[qid][tid] = (int(rel), cap)
    return q


def load_run(path):
    run = collections.defaultdict(list)
    for line in pathlib.Path(path).open(encoding="utf-8"):
        qid, rank, tid, score = line.split("\t")[:4]
        run[qid].append((int(rank), tid))
    return {q: [t for _, t in sorted(v)] for q, v in run.items()}


def cap_recall(ranked, judged, caps, k):
    covered = {judged[t][1] for t in ranked[:k] if t in judged and judged[t][0] == 2}
    return sum(c in covered for c in caps) / len(caps)


def recall(ranked, judged, k):
    rel = {t for t, (r, _) in judged.items() if r == 2}
    return len(rel & set(ranked[:k])) / len(rel) if rel else 0.0


def ndcg(ranked, judged, k):
    gain = lambda r: 2 ** r - 1
    dcg = sum(gain(judged.get(t, (0, ""))[0]) / math.log2(i + 2) for i, t in enumerate(ranked[:k]))
    ideal = sorted((r for r, _ in judged.values()), reverse=True)[:k]
    idcg = sum(gain(r) / math.log2(i + 2) for i, r in enumerate(ideal))
    return dcg / idcg if idcg else 0.0


METRICS = ["capR@5", "capR@10", "R@10", "nDCG@10", "judged@10"]


def per_query(run, queries, qrels):
    rows = {}
    for qid, q in queries.items():
        ranked, judged = run.get(qid, []), qrels[qid]
        rows[qid] = {
            "capR@5": cap_recall(ranked, judged, q["caps"], 5),
            "capR@10": cap_recall(ranked, judged, q["caps"], 10),
            "R@10": recall(ranked, judged, 10),
            "nDCG@10": ndcg(ranked, judged, 10),
            "judged@10": sum(t in judged for t in ranked[:10]) / 10,
        }
    return rows


def summarize(rows, queries):
    groups = collections.defaultdict(list)
    for qid, r in rows.items():
        groups["all"].append(r)
        groups[queries[qid]["type"]].append(r)
    return {g: {m: sum(r[m] for r in rs) / len(rs) for m in METRICS} | {"n": len(rs)}
            for g, rs in groups.items()}


def main(args):
    qrels_path = QRELS
    if args[:1] == ["--qrels"]:
        qrels_path, args = args[1], args[2:]
    paths = args
    queries, qrels = load_queries(), load_qrels(qrels_path)
    print("qrels:", pathlib.Path(qrels_path).name)
    print(f"{'run':28s} {'group':7s} {'n':>2s} " + " ".join(f"{m:>9s}" for m in METRICS))
    for p in paths:
        s = summarize(per_query(load_run(p), queries, qrels), queries)
        for g in ["all", "single", "multi", "vague"]:
            if g in s:
                print(f"{pathlib.Path(p).stem:28s} {g:7s} {s[g]['n']:2d} "
                      + " ".join(f"{s[g][m]:9.3f}" for m in METRICS))
        print()


if __name__ == "__main__":
    main(sys.argv[1:])
