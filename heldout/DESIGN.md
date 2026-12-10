# Held-out test set: design fixed BEFORE generating queries or running anything (2026-12-08)

Why: the 25 development requests (Q01–Q25) were written and labelled by the same people/models that built the
systems, and the methods were compared on them repeatedly. A claim needs a test set that played no part in that.

## Requests (50, new, H01–H50)
- Written by a separate model (Claude Sonnet, fresh context) that sees ONLY `heldout/servers.txt`: server name,
  number of tools, server summary. It never sees tool names/descriptions, our 25 requests, any result, or this
  project's findings. Users talk in goals and product names, not tool wording; the writer is told not to copy
  server-summary phrasing.
- Strata fixed in advance by the number of needed abilities: **0 (nothing in the catalogue can do it) ×10, 1 ×10,
  2 ×10, 3 ×10, 4–5 ×10**. Phrasing style rotates within each stratum: precise / casual goal / vague novice.
- Each request comes with a narrative and its abilities (C1..Cn), written by the same model before any retrieval.
- "0" requests are verified after writing: if the judges find any tool that can do the need, the request moves to
  the stratum it actually belongs to (reported).

## Systems (no tuning on the held-out set)
The same 13 systems with every parameter frozen from the development set: BM25 k1 = 1.2, b = 0.75; thesaurus as
written; RM3 with the setting chosen most often in the development cross-validation (fb_docs = 5, fb_terms = 5,
λ = 0.7); bge-small; RRF K = 60; cap 2 per server. Decomposition: Claude Haiku, fresh context, request text only,
the same prompt as `data/decomp_blind.tsv`.

## Labels
Pool = union of the top 10 of all 13 systems (judged@10 = 1.0 by construction). Two independent judges in fresh
contexts (judge A: Claude Sonnet, judge B: Claude Opus), each seeing only request, narrative, abilities and tool
text. Kappa between them is reported. Final label = agreed label; disagreements on "needed?" or ability are
adjudicated by a third pass and listed for Hans.

## Analysis (fixed now)
- Primary: capability recall@10, **split (hybrid) vs hybrid** and **split + whole vs hybrid**, on the 40 answerable
  requests; paired randomization test, 100,000 flips; bootstrap 95% CI of the difference.
- Secondary: all 13 systems vs BM25 (Bonferroni 0.05/13); results by number of needed abilities (1, 2, 3, 4–5).
- No-tool requests (10): every system still returns 10 tools. Can the top-1 score separate answerable from
  no-tool requests? AUROC of the top-1 score for BM25 and dense (raw scores). RRF-based systems (hybrid, split)
  only keep ranks, so the report states that they cannot abstain by score.
- Whatever the outcome, it is reported; the development-set numbers are not re-tuned after seeing it.
