"""Grade-contract B+ (a): measure tool-name splitting on its own.

bm25_nosplit = BM25 over the same text as bm25_base, but tool names are NOT split: "create_issue" and
"listTables" stay single tokens ("create_issue", "listtables"). Everything else (k1, b, fields, query
tokenisation) is unchanged, so bm25_nosplit -> bm25_base isolates the name splitting.

Its top 10 may contain tools no other run retrieved; those are unlabelled and count as not needed, so
judged@10 is reported next to the score.

Usage: python src/name_split_ablation.py   -> runs/bm25_nosplit.tsv, heldout/runs/bm25_nosplit.tsv
"""
import importlib
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]


def nosplit_tokens(text):
    return re.findall(r"[a-z0-9_]+", text.lower())


def run(root):
    sys.path.insert(0, str(root / "src"))
    for m in ["bm25", "evaluate", "run_bm25"]:
        sys.modules.pop(m, None)
    bm25 = importlib.import_module("bm25")
    ev = importlib.import_module("evaluate")
    rb = importlib.import_module("run_bm25")
    corpus, queries = bm25.load_corpus(), ev.load_queries()
    index = bm25.BM25([rb.base_text(d) for d in corpus], tokenizer=nosplit_tokens)
    out = {}
    for qid, q in queries.items():
        top, s = index.search(q["text"], 100)
        out[qid] = ([corpus[i]["id"] for i in top], [s[i] for i in top])
    rb.RUNS = root / "runs"
    rb.write_run("bm25_nosplit", out)
    sys.path.pop(0)
    print("wrote", root / "runs" / "bm25_nosplit.tsv", len(out), "queries")


if __name__ == "__main__":
    run(ROOT)
    run(ROOT / "heldout")
