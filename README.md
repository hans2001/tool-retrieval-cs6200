# Tool retrieval for LLM agents: does the top 10 cover every ability a request needs?

CS6200 (Information Retrieval), Northeastern University, Fall 2026 — final project of Chak Sing Ho.
Report: [`REPORT_DRAFT.md`](REPORT_DRAFT.md) / [`report_draft.pdf`](report_draft.pdf).

## What is here

| Path | Contents |
|---|---|
| `data/queries.tsv` | 25 development requests (id, type, needed abilities, text) |
| `data/qrels_draft.tsv` | development labels used in the report: `qid  tool_id  rel(0/1/2)  ability` |
| `data/judge2/` | second-judge labels and the strict / lenient label sets |
| `data/concat_labels_*.tsv` | labels for tools only the concat control retrieved |
| `data/decomp_blind.tsv` | the blind LLM sub-queries (split requests) |
| `heldout/DESIGN.md` | held-out design, written before any held-out run |
| `heldout/data/queries_raw.tsv` | 50 held-out requests with abilities and narratives |
| `heldout/data/labelsA_*.tsv`, `labelsB_*.tsv` | the two blind judges' held-out labels |
| `heldout/data/human_sheet.csv`, `human_key.tsv` | blind human labels for a random sample of 100 held-out pairs (`heldout/src/human_sample.py score`, `src/human_sensitivity.py`) |
| `runs/`, `heldout/runs/` | every run (top 100: `qid  rank  tool_id  score`) |
| `results/` | all numbers and figures in the report |
| `src/`, `heldout/src/` | code |

## Not included (download yourself)

- **Tool corpus (MCP-Zero).** `data/corpus.jsonl` is built from MCP-Zero's tool release
  (github.com/xfey/MCP-Zero; the data file `mcp_tools_with_embedding.json` is linked from that repo).
  Put it in `data/raw/` and run `python src/prepare_corpus.py`; copy the result to `heldout/data/corpus.jsonl`.
- **ToolLens** (COLT, Qu et al., 2024) is not redistributed here. Get it from the COLT authors and place it
  under `external/toollens/`; `src/toollens.py` describes the expected files.
- Dense embeddings (`*.npy`) are rebuilt by `src/run_dense.py` (bge-small-en-v1.5).

## Reproduce

```
python src/prepare_corpus.py
python src/run_bm25.py; python src/run_dense.py; python src/fusion.py; python src/run_qexp.py
python src/run_decomp.py decomp_blind.tsv _blind
python src/evaluate.py --qrels data/qrels_draft.tsv runs/*.tsv
python src/significance.py
python heldout/src/analyze_heldout.py
python src/concat_control.py; python src/name_split_ablation.py; python src/appendix_table.py
python src/figures.py
```

The LLM sub-queries are stored in `data/decomp_blind.tsv` and `heldout/data/decomp_blind.tsv`, so
re-running retrieval does not need an LLM.

## License

MIT (see `LICENSE`) for the code and for our own files: requests, abilities, labels, runs, results and the report.
It does not cover third-party data: the MCP-Zero tool collection (tool names and descriptions, some quoted in the
report's Appendix D) and ToolLens keep their own terms, which is why neither is included here.
