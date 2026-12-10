"""Write BM25 runs (top 100 per query) for the document-side expansion ablation.

Variants, each one change on top of the previous:
  bm25_base        server name + tool name + description, camel/snake split (current baseline)
  bm25_stem        + Porter stemming on query and documents ("emails" -> "email")
  bm25_stem_srv    + server description as extra text (anchor-text style context)

Usage: python src/run_bm25.py   -> runs/<variant>.tsv  (qid, rank, tool_id, score)
"""
import pathlib
import re

from nltk.stem import PorterStemmer

from bm25 import BM25, load_corpus
from evaluate import load_queries

ROOT = pathlib.Path(__file__).resolve().parent.parent
RUNS = ROOT / "runs"
_porter = PorterStemmer()


def split_tokens(text):
    text = re.sub(r"([a-z])([A-Z])", r"\1 \2", text)
    return re.findall(r"[a-z0-9]+", text.lower())


def stem_tokens(text):
    return [_porter.stem(t) for t in split_tokens(text)]


def base_text(d):
    return d["text"]


def srv_text(d):
    return f"{d['text']} {d['server_summary']}"


VARIANTS = {
    "bm25_base": (base_text, split_tokens),
    "bm25_stem": (base_text, stem_tokens),
    "bm25_stem_srv": (srv_text, stem_tokens),
}


def write_run(name, ranked_by_qid, depth=100):
    RUNS.mkdir(exist_ok=True)
    with (RUNS / f"{name}.tsv").open("w", encoding="utf-8") as f:
        for qid, (ids, scores) in ranked_by_qid.items():
            for r, (tid, sc) in enumerate(zip(ids[:depth], scores[:depth]), 1):
                f.write(f"{qid}\t{r}\t{tid}\t{sc:.4f}\n")


def main():
    corpus, queries = load_corpus(), load_queries()
    for name, (field, tok) in VARIANTS.items():
        bm25 = BM25([field(d) for d in corpus], tokenizer=tok)
        out = {}
        for qid, q in queries.items():
            top, s = bm25.search(q["text"], 100)
            out[qid] = ([corpus[i]["id"] for i in top], [s[i] for i in top])
        write_run(name, out)
        print("wrote", name)


if __name__ == "__main__":
    main()
