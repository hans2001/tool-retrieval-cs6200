"""Dense retrieval runs with an open embedding model (BAAI/bge-small-en-v1.5, 384-d).

Why this model: the 3,072-d embeddings shipped with the corpus come from an undocumented
model, so results with them can't be reproduced or explained. bge-small is open, small
(~130 MB, runs on CPU) and documented: CLS pooling, L2-normalised, and queries get the
instruction prefix below (documents don't).

Variants (same document fields as the BM25 ablation, so the two can be compared):
  dense       server name + tool name + description   (= bm25_base text)
  dense_srv   + server summary                         (= bm25_stem_srv text)

Usage: python src/run_dense.py   -> runs/dense.tsv, runs/dense_srv.tsv (top 100 per query)
Document embeddings are cached in data/emb_<variant>.npy.
"""
import pathlib

import numpy as np
import torch
from transformers import AutoModel, AutoTokenizer

from bm25 import load_corpus
from evaluate import load_queries
from run_bm25 import base_text, srv_text, write_run

ROOT = pathlib.Path(__file__).resolve().parent.parent
MODEL = "BAAI/bge-small-en-v1.5"
QUERY_PREFIX = "Represent this sentence for searching relevant passages: "
VARIANTS = {"dense": base_text, "dense_srv": srv_text}


class Encoder:
    def __init__(self, name=MODEL):
        self.tok = AutoTokenizer.from_pretrained(name)
        self.model = AutoModel.from_pretrained(name).eval()

    @torch.no_grad()
    def encode(self, texts, batch=64):
        out = []
        for i in range(0, len(texts), batch):
            enc = self.tok(texts[i:i + batch], padding=True, truncation=True,
                           max_length=512, return_tensors="pt")
            cls = self.model(**enc).last_hidden_state[:, 0]          # CLS pooling
            out.append(torch.nn.functional.normalize(cls, dim=-1).numpy())
        return np.vstack(out)


def main():
    corpus, queries = load_corpus(), load_queries()
    ids = [d["id"] for d in corpus]
    enc = Encoder()
    qids = list(queries)
    qvec = enc.encode([QUERY_PREFIX + queries[q]["text"] for q in qids])
    for name, field in VARIANTS.items():
        cache = ROOT / "data" / f"emb_{name}.npy"
        if cache.exists():
            dvec = np.load(cache)
        else:
            dvec = enc.encode([field(d) for d in corpus])
            np.save(cache, dvec)
        sims = qvec @ dvec.T                                       # cosine (vectors are normalised)
        out = {}
        for qi, qid in enumerate(qids):
            order = np.argsort(-sims[qi])
            out[qid] = ([ids[j] for j in order], [float(sims[qi, j]) for j in order])
        write_run(name, out)
        print(f"wrote runs/{name}.tsv  ({dvec.shape[0]} docs x {dvec.shape[1]} dims)")


if __name__ == "__main__":
    main()
