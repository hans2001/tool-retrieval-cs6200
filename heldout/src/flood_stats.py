"""Sibling-flood check for multi-ability queries (used by slides v2 and the report).

For every run and every multi-ability query: which server holds the most tools in the
top 10, how many, and how many of the query's needed abilities the top 10 covers
(an ability is covered when a tool labelled 2 for it is in the top 10).
A "flood" = one product (server name) holds >= FLOOD of the top 10.
The per-server-id count is printed too: some products have two servers.

Usage: python src/flood_stats.py [--qrels data/qrels_draft.tsv]
"""
import collections
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
RUNS = ["bm25_base", "bm25_stem", "bm25_stem_srv", "dense", "dense_srv"]
FLOOD = 8


def main(argv):
    qrels_path = ROOT / "data" / "qrels_draft.tsv"
    if argv[:1] == ["--qrels"]:
        qrels_path = pathlib.Path(argv[1])
    corpus = {}
    for line in (ROOT / "data" / "corpus.jsonl").open(encoding="utf-8"):
        d = json.loads(line)
        corpus[d["id"]] = d
    queries = {}
    for line in (ROOT / "data" / "queries.tsv").open(encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        qid, qtype, caps, _ = line.rstrip("\n").split("\t")
        queries[qid] = (qtype, caps.split(";"))
    qrels = collections.defaultdict(dict)
    for line in qrels_path.open(encoding="utf-8"):
        if line.startswith("#") or not line.strip():
            continue
        qid, tid, rel, cap = line.rstrip("\n").split("\t")
        qrels[qid][tid] = (int(rel), cap)

    floods = []
    for name in RUNS:
        run = collections.defaultdict(list)
        for line in (ROOT / "runs" / f"{name}.tsv").open(encoding="utf-8"):
            qid, rank, tid = line.split("\t")[:3]
            run[qid].append((int(rank), tid))
        for qid, (qtype, caps) in queries.items():
            if qtype != "multi":
                continue
            top = [t for _, t in sorted(run[qid])][:10]
            # group by product = server NAME (two Discord / two Stripe servers count as one product)
            server, n = collections.Counter(corpus[t]["server"] for t in top).most_common(1)[0]
            sid_n = collections.Counter(t.split("_")[0] for t in top).most_common(1)[0][1]
            covered = {qrels[qid][t][1] for t in top if t in qrels[qid] and qrels[qid][t][0] == 2}
            got = len(covered & set(caps))
            print(f"{name:14s} {qid} top server {server:20s} {n:2d}/10 (one server id: {sid_n:2d})  abilities {got}/{len(caps)}")
            if n >= FLOOD:
                floods.append((name, qid, server, n, got, len(caps)))
        print()
    full = sum(1 for f in floods if f[4] == f[5])
    print(f"floods (one server >= {FLOOD}/10): {len(floods)} cases; all abilities covered in {full}")
    for f in floods:
        print("  ", f)


if __name__ == "__main__":
    main(sys.argv[1:])
