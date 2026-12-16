# Tool retrieval for LLM agents: does the top 10 cover every ability a request needs?

CS6200 Information Retrieval, Northeastern University, Fall 2026. Final project of Chak Sing Ho.

**Start here: [`report.pdf`](report.pdf)** (10 pages with figures; same text as [`REPORT.md`](REPORT.md)). Part 1 (Sections 1–8,
about 6 pages) answers the project questions in the order the assignment asks them; Part 2 shows six sample
requests with narratives and judged tools. Everything the report does not print is in this repository.

## The project in four lines

- **Task.** An agent can connect to thousands of tools (MCP servers) but can load only about 10. Given a user request,
  retrieve a top 10 that contains a tool for *every ability* the request needs.
- **Metric.** Capability recall@10 = share of the request's needed abilities that have at least one needed tool in the
  top 10 (R@10 and nDCG@10 are also reported). Paired randomization test against BM25, Bonferroni over 13 tests.
- **Data.** 2,797 MCP tools; 25 development requests, 50 held-out requests (written by a separate model, run with every
  system frozen), and an external check on ToolLens. Every request has a narrative and graded labels (0 / 1 / 2 + ability).
- **Result.** Of 13 retrievers, only an LLM rewrite of the request into one short tool-like query per ability clearly
  beats BM25 (held-out: hybrid 0.56 → split + whole 0.75, 14 requests better, 0 worse, p = 0.0001). A control shows the
  gain comes mostly from the LLM's wording, not from separate rankings, and on ToolLens the gain does not replicate.

## Where to find each part of the final-report requirements

| Requirement | Report | Files |
|---|---|---|
| What the task is and why it matters | §1 | |
| What the queries look like | §2, Part 2 | all requests: `data/queries.tsv`, `heldout/data/queries_raw.tsv` |
| What a relevant result is, and how many there are | §3 | see "Which label file is the real one" below |
| How results should be organized | §4 | `runs/`, `heldout/runs/` |
| Evaluation metrics and significance testing | §5 | `src/evaluate.py`, `src/significance.py` |
| Implementation (13 systems, held-out design) | §6 | `src/`, `heldout/src/`, `heldout/DESIGN.md` |
| Every system on every metric | §7, Table 1, Figure 1 | `results/appendix_table.md` (also by request type), `results/final_table.txt` |
| Analysis: tool-side text, LLM rewriting, held-out, concat control | §7.1, §7.2 | `heldout/results/heldout.txt`, `results/concat_control.txt`, `results/name_split.txt` |
| External check (ToolLens, ToolRet) | §7.3, Figure 4 | `results/toollens.txt`, `results/toollens_analysis.txt`, `results/external_summary.txt`, `external/DESIGN_more_datasets.md` |
| Requests no tool can serve | §7.4 | `heldout/results/heldout.txt`, `heldout/results/abstain_rrf.txt` |
| Error analysis | §7.5 | `results/error_analysis.md` |
| Label quality (second judge, blind human check) | §3 | `results/judge2.txt`, `heldout/results/human_check.txt`, `results/human_sensitivity.txt` |
| Grade contract milestones and who did what | §9 | |
| Sample queries, narratives, relevant and non-relevant results | Part 2 (6 requests) | all 75: `results/appendix_examples.md` |

## Which label file is the real one

| Set | Labels behind every reported number | Format |
|---|---|---|
| Development (25 requests) | `data/qrels_draft.tsv`, plus `data/concat_labels_opus.tsv` for tools only the concat control retrieved | `qid  tool_id  rel  ability` |
| Held-out (50 requests) | the final rule over two blind judges: `heldout/data/labelsA_*.tsv` and `labelsB_*.tsv` (+ `concatA.tsv`, `concatB.tsv`) | `qid  tool_id  rel  ability` |

`rel`: 2 = needed (the tool, as described, can do one of the request's abilities), 1 = related or partial substitute,
0 = not useful. `ability` is C1, C2, ... from the request's ability list. Tools that were never pooled count as 0.

The name `qrels_draft.tsv` is historical. An LLM drafted rounds 2–5 of the development labels, a second model relabelled
all 1,180 rows blind (`data/judge2/`), and I checked round 1 and the 15 decisive disagreements
(`data/hans_decisions.tsv`). It holds the final development labels (report §3); `data/qrels.tsv` is round 1 only.
The held-out final rule is `final()` in `heldout/src/analyze_heldout.py`; the 26 judge disagreements it counts as
"not needed" are listed in `heldout/data/disagree.tsv`.

## Reproduce

Tested with Python 3.13 on Windows, from a fresh clone of this repository.

**1. Every number and figure from the stored runs and labels (no downloads, about 2 minutes).**
Needs `numpy` and `matplotlib`.

```
python src/evaluate.py --qrels data/qrels_draft.tsv runs/bm25_base.tsv runs/bm25_stem.tsv runs/bm25_stem_srv.tsv runs/bm25_thes.tsv runs/bm25_rm3.tsv runs/dense.tsv runs/dense_srv.tsv runs/hybrid.tsv runs/bm25_srv_cap.tsv runs/hybrid_cap.tsv runs/decomp_bm25_blind.tsv runs/decomp_hybrid_blind.tsv runs/decomp_bm25.tsv runs/decomp_hybrid.tsv
python src/significance.py runs/bm25_base.tsv runs/bm25_stem.tsv runs/bm25_stem_srv.tsv runs/bm25_thes.tsv runs/bm25_rm3.tsv runs/dense.tsv runs/dense_srv.tsv runs/hybrid.tsv runs/bm25_srv_cap.tsv runs/hybrid_cap.tsv runs/decomp_bm25_blind.tsv runs/decomp_hybrid_blind.tsv runs/decomp_bm25.tsv runs/decomp_hybrid.tsv
python src/significance.py runs/bm25_stem_srv.tsv runs/hybrid.tsv runs/bm25_srv_cap.tsv runs/bm25_thes.tsv runs/decomp_hybrid_blind.tsv
python heldout/src/analyze_heldout.py
python src/appendix_table.py
python heldout/src/human_sample.py score
python src/human_sensitivity.py
python src/figures.py
```

These produce `results/final_table.txt` (first command), `results/significance.txt` (second and third; run the second
again with `--metric nDCG@10` for its nDCG block), `heldout/results/heldout.txt`, `results/appendix_table.md`,
`results/name_split.txt`, `heldout/results/human_check.txt`, `results/human_sensitivity.txt` and the four figures.
In our fresh-clone test every output matched the stored file, except that randomization-test p-values can differ in the
fourth decimal.

**2. Re-running retrieval (needs the tool corpus).** Also needs `torch`, `transformers` (bge-small-en-v1.5 is
downloaded on first use), `nltk` (Porter stemmer) and `scipy`.

1. Download MCP-Zero's tool file `mcp_tools_with_embedding.json` (linked from github.com/xfey/MCP-Zero) into `data/raw/`.
2. Run `python src/prepare_corpus.py`, then copy `data/corpus.jsonl` to `heldout/data/corpus.jsonl`.
3. Development: `python src/run_bm25.py`, `python src/run_dense.py`, `python src/fusion.py`, `python src/run_qexp.py`,
   `python src/run_decomp.py decomp_blind.tsv _blind` (with no arguments it runs the informed splitter, `decomp.tsv`).
4. Held-out: the same scripts under `heldout/src/`, then `python heldout/src/abstain_rrf.py`.
5. Controls: `python src/concat_control.py`, `python src/name_split_ablation.py`.

No LLM or API key is needed: the LLM sub-queries are stored in `data/decomp_blind.tsv` and `heldout/data/decomp_blind.tsv`
(the prompt is in the header of `data/decomp.tsv`), and all LLM labels are stored as files.

**3. ToolLens (§7.3).** Not redistributed. Get the ToolLens data from the COLT repository (github.com/quchangle1/COLT,
`datasets/ToolLens`), place it under `external/toollens/` as described at the top of `src/toollens.py`, then run
`python src/toollens.py` and `python src/toollens_analysis.py`.

**4. ToolRet subsets (§7.3).** Not redistributed. Download `mangopy/ToolRet-Queries` and `mangopy/ToolRet-Tools` from Hugging Face into `external/toolret_raw/`, then run `python src/prepare_toolret.py`, `python src/external_eval.py <toolbench|ultratool|reversechain>` and `python src/external_summary.py`. The design and predictions were fixed before any run in `external/DESIGN_more_datasets.md`.

## Repository layout

```
report.pdf, REPORT.md   the final report
data/                   development requests, sub-queries, labels (judge2/ = second judge and strict / lenient sets)
runs/                   development runs, top 100 per request: qid  rank  tool_id  score
results/                every number, table and figure in the report
src/                    code for development, ToolLens, controls, figures and appendices
heldout/DESIGN.md       held-out design, fixed before any held-out run
heldout/data/           held-out requests, pool (tool ids and names only), judge labels, human sample
heldout/runs/           held-out runs
heldout/results/        held-out analysis, abstention check, human-label check
heldout/src/            held-out copies of the pipeline (parameters frozen from development)
```

## Who did what

Claude models (Anthropic) drafted the development requests Q07–Q25, wrote the held-out requests, drafted and judged
labels, and wrote the sub-queries; report §8 explains why one model family in every role is the
main limitation. Code was written with the help of Claude Code. I designed the study and the metric, ran the
experiments, labelled development
round 1, decided the 15 decisive label disagreements, and labelled a blind random sample of 100 held-out pairs
(report §3).

## Not included

- The MCP-Zero tool collection (`corpus.jsonl`) and its tool descriptions: its license is not stated, so only tool ids
  and names are here. Part 2 of the report quotes short descriptions as examples.
- ToolLens (no license).
- Dense embeddings (`*.npy`); `run_dense.py` rebuilds them.

## License

MIT (see `LICENSE`) for the code and for our own files: requests, abilities, labels, runs, results and the report.
It does not cover third-party data: the MCP-Zero tool collection (tool names and descriptions, some quoted in
Part 2 of the report) and ToolLens keep their own terms, which is why neither is included here.
