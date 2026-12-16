# Design: does splitting a request into LLM sub-queries help or hurt, by dataset? (more external datasets)

Written 2026-12-11 BEFORE any retrieval run or sub-query generation on the new datasets. Only label statistics
and request–tool word overlap (which need no system output) were computed before this file was written
(`python src/external_eval.py <name> --overlap-only`). No tuning after results.

## Question
On MCP (our labels) split helped (dev, held-out); on ToolLens (external labels) it hurt. Is ToolLens a one-off,
or part of a pattern? Test on 3 more public tool-retrieval sets whose labels we did not write.

## Datasets (all from ToolRet, Shi et al. 2025, arXiv:2503.01763; HF `mangopy/ToolRet-Queries` + `mangopy/ToolRet-Tools`)
ToolRet re-packages many older tool-use datasets into one retrieval format (query, labels = needed tool ids,
tool `documentation`). We take three subsets where most requests need >= 2 tools:

| name | source | queries in ToolRet | tool pool used | needed tools/query (sample) | multi-tool share (sample) | why |
|---|---|---|---|---|---|---|
| toolbench | ToolBench (Qin et al. 2023), RapidAPI | 1,100 | 13,862 (all `toolbench_tool_*`) | 1:11, 2:195, 3:70, 4:16, 5:6, 6:2 | 0.96 | the standard multi-tool benchmark; RapidAPI like ToolLens but requests are generated per API, with long param-heavy docs (template_response) |
| ultratool | UltraTool (Huang et al. 2024) | 500 | 1,171 (all `ultraTool_tool_*`) | 1:85, 2:142, 3:57, 4:14, 5:2 | 0.72 | different domain/style: everyday tasks (files, flights, calendar), JSON-schema tools, requests written for multi-step plans |
| reversechain | ReverseChain (Zhang et al. 2023) | 200 | 783 (all `reversechain_tool_*`) | 2:34, 3:148, 4:17, 5:1 | 1.00 | short requests whose intermediate tools are implicit (e.g. "weather for Burning Man on its start day" needs FindEventCity + FindEventDate + GetWeatherForecast) |

Candidates not chosen: MetaTool (only 10% multi-tool in ToolRet), ToolBench-SAM (3%), ToolInk (math/code
functions, far from agent tool use), ToolACE/APIGen (22–29% multi-tool), small sets (<60 queries). COLT's ToolLens
is already done. Data: `external/toolret_raw/` (downloaded 2026-12-11, HF dataset sha b8c76ad3); the HF cards state
no license, so data are used for this course project only and not redistributed (see external/toolret_raw/README.md).

## Fixed choices
- **Sample**: 300 random test queries per dataset (`numpy.random.default_rng(0).choice(n, 300, replace=False)`,
  sorted), or all if fewer (ReverseChain: all 200). ToolRet has no train/test split for these; all queries are eval queries.
- **Request text**: the ToolRet `query` field only ("w/o instruction" setting). The `instruction` field (written by
  ToolRet authors, describes the needed tools) is NOT used — it would leak tool wording.
- **Tool pool**: the source dataset's own tools (id prefix), not ToolRet's 37k mixed "web" pool. Reason: closer to
  the original benchmark, and keeps CPU dense encoding sensible. Decided before running; no subsampling inside a pool.
- **Tool text**: ToolRet's `documentation` string as distributed (JSON with name, description, parameters; for
  ToolBench also category, method and template_response). This is the dataset's standard text (what ToolRet's
  baselines index). ToolLens likewise used its full text with params and return schema.
- **Labels**: needed tools = ids in `labels` (all relevance 1). Each label also carries a copy of the tool doc; it
  is ignored (in UltraTool that copy is wrong — every label shows `market_trend_analysis`); the doc comes from the pool by id.
- **Sub-queries**: same prompt as data/decomp.tsv, generated BLIND by Claude Haiku subagents that see only the
  request texts (batches of 100–150) + the prompt, never tool texts or labels. Missing sid -> whole request (counted).
- **Systems** (exactly as src/toollens.py, code: src/external_eval.py): bm25 (Porter-stemmed BM25), dense
  (bge-small-en-v1.5, CLS, query prefix), hybrid = RRF K=60 (bm25, dense), decomp_bm25 / decomp_dense /
  decomp_hybrid (each sub-query retrieved, all rankings RRF-fused), decomp_whole (decomp_hybrid rankings + the
  whole-request bm25 and dense rankings in one RRF). Depth 100.
- **Metrics**: R@10 (share of needed tools in top 10), COMP@10 (all needed in top 10), nDCG@10 (binary).
- **Tests** (primary, two per dataset): decomp_hybrid vs hybrid, decomp_whole vs hybrid, on R@10; paired
  randomization test (100k, two-sided) + bootstrap 95% CI; W/L. COMP@10 and nDCG@10 reported as secondary.
  With 3 new datasets × 2 primary tests, Bonferroni threshold 0.05/6 = 0.0083 is also reported.
- **Overlap** (same measure as src/toollens_analysis.py): share of a request's stemmed non-stopword words that occur
  in the text of at least one needed tool.

## Predictions (fixed now, from overlap only)
Hypothesis: "rewriting hurts when requests already share specific words with the needed tool text; it helps when
request wording is far from tool text".

Known points: MCP dev overlap 0.349 -> split helped (+0.32 capR@10); ToolLens overlap 0.272 -> split hurt
(-0.107 R@10). **The two known points already go against the cross-dataset version of the hypothesis** (the
dataset with the higher overlap is the one where split helped), so the dataset-level overlap is not expected to be
a strong predictor; the within-dataset version (ToolLens rho = -0.295) is the better-supported one.

Overlap on the new samples (computed before any run):
- toolbench 0.420 (tool texts median 49 words; template_response inflates it)
- ultratool 0.298
- reversechain 0.298
- (toollens recomputed with the new script: 0.272 — matches results/toollens_analysis.txt)

Rule P1 (dataset-level sign, decomp_hybrid vs hybrid R@10): overlap >= ToolLens's 0.272 -> split HURTS (negative
mean difference); below -> helps. All three new datasets are at or above 0.272, so P1 predicts **negative for all
three** (toolbench most clearly). Same sign predicted for decomp_whole vs hybrid but smaller in size (it kept the
whole request on ToolLens: -0.002).

Rule P2 (within dataset): Spearman rho(overlap, split gain) < 0 in each dataset (as on ToolLens).

A prediction "held" if the observed mean difference has the predicted sign (P1) / rho has the predicted sign (P2);
it is "supported" only if additionally p < 0.05.

Secondary expectation (qualitative, not from overlap, stated so it can fail): ReverseChain requests leave the
intermediate tools implicit; if the blind sub-queries name those steps, split could help there despite P1.

## Outputs
results/external_<name>.txt (+ _perquery.tsv), results/external_summary.txt (src/external_summary.py).
