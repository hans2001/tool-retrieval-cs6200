"""Build external/<name>/ for three ToolRet subsets (Shi et al. 2025, arXiv:2503.01763), same layout as external/toollens/.

Raw data: external/toolret_raw/ (HF mangopy/ToolRet-Queries + mangopy/ToolRet-Tools, downloaded 2026-12-11,
dataset sha b8c76ad3). See external/DESIGN_more_datasets.md for the fixed choices used here:
  - tool pool = every ToolRet tool whose id starts with the subset's prefix (the source dataset's own tools),
    not the 37k mixed "web" pool
  - tool text = ToolRet's `documentation` string as distributed (name + description + parameters, plus
    template_response for ToolBench) -- the text ToolRet's own baselines index
  - query text = the `query` field only (ToolRet's "w/o instruction" setting); the `instruction` field is ignored
  - needed tools = ids in `labels` (all relevance 1); the label's embedded `doc` copy is ignored (wrong in UltraTool)
  - sample = 300 random queries (numpy default_rng(0).choice without replacement, sorted), or all if fewer

Usage: python src/prepare_toolret.py
"""
import json
import pathlib

import numpy as np
import pyarrow.parquet as pq

ROOT = pathlib.Path(__file__).resolve().parent.parent
RAW = ROOT / "external" / "toolret_raw"
SUBSETS = {  # name: (ToolRet config, tool-id prefix, sid prefix)
    "toolbench": ("toolbench", "toolbench_tool_", "B"),
    "ultratool": ("ultratool", "ultraTool_tool_", "U"),
    "reversechain": ("reversechain", "reversechain_tool_", "R"),
}


def main():
    web = pq.read_table(RAW / "tools_web.parquet").to_pylist()
    for name, (cfg, prefix, sp) in SUBSETS.items():
        out = ROOT / "external" / name
        (out / "qrels").mkdir(parents=True, exist_ok=True)
        pool = [t for t in web if t["id"].startswith(prefix)]
        pool_ids = {t["id"] for t in pool}
        with (out / "corpus.jsonl").open("w", encoding="utf-8") as f:
            for t in pool:
                f.write(json.dumps({"_id": t["id"], "text": t["documentation"]}, ensure_ascii=False) + "\n")
        qs = pq.read_table(RAW / "q" / cfg / "q.parquet").to_pylist()
        missing_labels = 0
        with (out / "qrels" / "test.tsv").open("w", encoding="utf-8") as f, \
                (out / "queries.jsonl").open("w", encoding="utf-8") as fq:
            f.write("query-id\tcorpus-id\tscore\n")
            for q in qs:
                fq.write(json.dumps({"_id": q["id"], "text": q["query"].strip()}, ensure_ascii=False) + "\n")
                for lab in json.loads(q["labels"]):
                    if lab["id"] not in pool_ids:
                        missing_labels += 1
                    f.write(f"{q['id']}\t{lab['id']}\t{lab.get('relevance', 1)}\n")
        n = len(qs)
        idx = sorted(np.random.default_rng(0).choice(n, 300, replace=False)) if n > 300 else list(range(n))
        with (out / "sample300.tsv").open("w", encoding="utf-8") as f:
            for i, j in enumerate(idx):
                text = " ".join(qs[j]["query"].split())          # one line per request
                f.write(f"{sp}{i:03d}\t{qs[j]['id']}\t{text}\n")
        print(f"{name}: pool {len(pool)} tools, {n} queries, sampled {len(idx)}, label ids not in pool {missing_labels}")


if __name__ == "__main__":
    main()
