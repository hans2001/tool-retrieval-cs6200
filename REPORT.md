# Tool Retrieval for LLM Agents: Does the Top k Cover Every Ability a Request Needs?

Chak Sing Ho · CS6200 Fall 2026 · Final report

> Length: the text (Sections 1–8, including tables) is at most 7 pages; Figures 1–4 and the Appendices are extra. Code, runs and labels: <https://github.com/hans2001/tool-retrieval-cs6200> (numbers from `results/*.txt` and `heldout/results/heldout.txt`).

## Abstract
LLM agents can connect to thousands of tools, but only about ten fit in the model's context, so a retriever picks them first. If a needed tool is not among them, the agent fails however good the model is. We ask: for each ability a request needs (e.g. "query the database" *and* "fill a spreadsheet"), does the top 10 contain a tool for it? We call this share *capability recall@10*. On a new test collection of 2,797 MCP tools and 75 labelled requests, we compare 13 retrievers. The usual fixes (adding text to tool descriptions, embeddings, or both combined) do not measurably beat keyword search (BM25). What helps is an LLM rewrite of the request into one short query per needed tool, in the words tool descriptions use; we search each query separately and merge the lists (*splitting*). On 40 new requests, written by a separate model and run with every system frozen, splitting plus a search on the original request raises capability recall@10 from 0.56 to 0.75 (14 requests better, none worse). A control added afterwards, which joins the same short queries into one search, scores about the same (development 0.88 vs 0.94, held-out 0.78 vs 0.71; neither difference significant), so the gain comes mostly from the LLM's wording, not from searching each ability separately. Splitting alone gains half as much as during development (+0.15 vs +0.32), and on another dataset (ToolLens), whose requests already use the tools' own words, splitting alone makes results worse (0.47 to 0.36). Finally, no retriever can say "no tool fits": every system returns ten tools even for requests nothing can serve. For builders: rewrite the request with an LLM, but keep the original request in the merge, and add a "no suitable tool" check. For researchers: small self-built benchmarks overstate gains, so test on held-out and external data.

## 1. Introduction
A user types one request to an LLM agent; a retriever ranks the tools; the agent loads the top k (k = 5 or 10) and plans its calls with them. If a needed tool is not in the top k, the agent cannot do the task, however good the model is, and nothing tells the user why. A development request has a median of 4 tools labelled "needed" (range 1 to 15). The output is a short ranked list for the agent to load, and a good list covers each needed ability at least once rather than repeating one ability.

**Why it matters.** Loading every tool is not an option: the names, descriptions and parameter schemas of the 2,797 tools in our corpus come to roughly 100,000 tokens, against a few hundred for a top-10 list. So retrieval sits in front of every tool call. For *industry*, a retrieval miss is an end-to-end failure that no amount of model quality can repair, and the fixes people reach for first (richer tool descriptions, embeddings) are cheap to try but, on our collection, do not fix it. For *academic work*, tool retrieval differs from document retrieval in ways that standard test collections do not capture: a request needs a *set* of abilities rather than one relevant document, interchangeable tools should count once, and some requests should get no tool at all.

Two things make this harder than document retrieval. First, tool text is short and generic: the median MCP tool description has 7 words, and 13 tools are named just `search` (ignoring case). Second, one request often needs several abilities ("pull last month's sales from our database and put them in a spreadsheet" needs a SQL tool *and* a spreadsheet tool), and the top k must cover all of them.

**What is missing.** Prior tool-retrieval work (COLT, Re-Invoke; Section 1.1) already asks for complementary tools and splits requests by intent, but it reports average gains on LLM-generated benchmarks; it does not show which kinds of request the gain comes from, on which data it reverses, or whether a retriever can tell that no tool fits.

**Research question.** The target is whether the top 10 covers every ability a request needs (capability recall@10). The means are two kinds of expansion: document-side (add text to tools) and query-side (add words to the request, or have an LLM rewrite and split it). We ask which kind raises coverage, for which kind of request (one ability, several abilities, a vague goal), and whether the gain holds on new requests and on another dataset.

**Contributions.**

1. A test collection for MCP tool retrieval with ability labels: 75 requests (25 development, 50 held-out, including 10 that no tool can serve) over 2,797 tools, with 3,373 graded labels. Each needed tool is tagged with the ability it covers, so two interchangeable "send message" tools count once.
2. Why document-side expansion fails on tools: server-level text lifts every tool of a server (the *sibling flood*), which helps one-ability requests and hurts multi-ability ones; the average hides both.
3. A failure taxonomy of 24 missed (request, ability) pairs: most misses are on the query side (vocabulary mismatch, one ability filling the list, abilities never named).
4. LLM rewriting of the request into tool words, tested as intent splitting (as in Re-Invoke; one short query per ability, each searched separately, the rankings merged with RRF), wins on both MCP sets, including a held-out set whose analysis was fixed in advance, but loses on ToolLens; keeping the whole request in the fusion is the only variant that is never worse than the whole-request hybrid. A control added afterwards shows that the gain comes mostly from the tool-like wording, not from one ranking per ability.
5. No retriever abstains (answers "no suitable tool"): BM25's raw top score can flag requests that no tool can serve, but the fused RRF score, which every split system uses, cannot.

### 1.1 Related work
COLT (Qu et al., 2024) shows that semantic matching returns redundant tools and misses complementary ones; it proposes COMP@K (all needed tools in the top K) and the ToolLens dataset. Our capability recall@k is close to COMP@K but gives partial credit per ability and lets equivalent tools substitute for each other. Re-Invoke (Chen et al., 2024) uses an LLM to extract the intents of a request and ranks tools per intent, and reports large gains for multi-tool retrieval. MCP-Zero (Fei et al., 2025), the source of our corpus, lets the agent write structured tool requests and routes them first to a server, then to a tool. Capability recall is a form of subtopic recall (Zhai et al., 2003), and one sub-query per ability is the idea behind explicit, aspect-based diversification (Agrawal et al., 2009; Santos et al., 2010); tool benchmarks such as ToolBench (Qin et al., 2024) also use LLM-generated requests. Our splitting result confirms the gain reported by this line of work, but not its proposed mechanism (one ranking per intent), so we present it as a replication; what we add is a controlled comparison of document-side and query-side expansion on MCP tools, a held-out replication, a failure analysis and a counter-example (ToolLens). Learned document expansion (doc2query, Nogueira et al., 2019; DeepCT, Dai and Callan, 2020) is not tested here; we use RM3 (Abdul-Jaleel et al., 2004) and RRF (Cormack et al., 2009).

## 2. Test collection
We found no existing dataset with all three of: MCP tools, ability-level labels (interchangeable tools count once), and requests built so that no tool can serve them. ToolLens and ToolBench use API tools labelled per tool; MCP-Zero releases tools but no labelled requests. So we built one.

### 2.1 Corpus and requests
The corpus is MCP-Zero's tool release: 2,797 tools from 308 MCP server entries (293 distinct names), one record per tool (server name, server summary, tool name, description, parameters). 514 tools have descriptions under 5 words and 69 descriptions are exact duplicates.

The 25 development requests are 10 single-ability, 10 multi-ability and 5 vague requests (Appendix A), written as natural-language tasks of 5–17 words (median 9; held-out requests: 9–30, median 19). Each has a narrative and a list of needed abilities (C1, C2, ...), written before looking at any system's results. I wrote Q01–Q06; an LLM drafted Q07–Q25 from the server list (so every needed ability exists in the corpus), and I reviewed them.

### 2.2 Pooling and labels
The pool is the union of the top 10 of every run, plus up to 8 keyword matches per needed ability; it was extended in five rounds as systems were added, until every run had all of its top 10 labelled (judged@10 = 1.0). (The held-out pool, Section 2.3, has no keyword additions.) Labels: 0 = not useful, 1 = related or partial substitute, 2 = needed, plus the ability a useful tool covers (1,180 development labels).

**Rule for "needed" (2) vs "related" (1).** If the request names a product ("postgres", "slack"), a tool for that product is 2, and a tool that works only under a condition the request does not state is 1: a specific host (Neon or Azure for "our postgres database"), a third-party connector (Dynatrace's Slack sender), or an ID or template the user did not give. If the request names no product ("the team chat"), any tool that can do the ability is 2. Tools are judged as described: a tool whose text is too brief to show what it does (an underspecified tool) is not labelled needed, consistent with the instructor's guidance; we never call tools to find out.

**Who labelled.** I labelled round 1 (55 rows); an LLM drafted rounds 2–5 from the narratives. Instead of trusting the draft, a second model in a fresh context (it saw only the request, narrative, abilities and tool text, never the draft) relabelled all 1,180 rows. Agreement is 90.8% on 0/1/2 (kappa 0.77) and 97.4% on "needed?" (kappa 0.88); we report kappa because about 80% of labels are 0, so raw agreement is inflated by chance. The judges never disagree by two levels (0 vs 2). Agreement between two models is not the same as correctness (Section 7). I checked by hand the 15 disagreements that could change a main result (tools in the top 10 of the main systems): in all 15 the draft said 1 and the second judge said 2, and under the rule above I kept all 15 at 1. These rows were picked because the judges disagreed, so they are not a random-sample estimate of label quality. The main comparison stays significant under four label sets: the draft, the second judge's, their intersection (strict) and their union (lenient).

### 2.3 Held-out test set
The development requests were used to build and compare the systems, so their results may be optimistic. Before running anything on it, we wrote a held-out design (`heldout/DESIGN.md`): 50 requests written by a separate model in a fresh context that saw only the server list (no tool text, no results), 10 each needing 0, 1, 2, 3 or 4–5 abilities, with phrasing rotating between precise, casual and vague. The primary analysis was fixed in advance: split vs hybrid and split + whole vs hybrid. All 13 systems ran with parameters frozen from development. The pool is the top 10 of every system (2,193 pairs), labelled by two blind judges (kappa 0.92 on "needed?"). *Human check (added after all results):* I labelled a random sample of 100 pooled pairs (40, 30 and 30 drawn from final labels 2, 1 and 0) without seeing any LLM label. Re-weighted to the pool, agreement with the final labels is kappa 0.87 on "needed?" and 0.65 on 0/1/2, and where we both said "needed" the ability matched in 37 of 37 pairs. The 7 "needed?" disagreements go both ways (4 up, 3 down); with my labels on these 100 pairs, split vs hybrid is +0.14 (p = 0.013) and split + whole vs hybrid +0.19 (p = 0.0001), both still below 0.025. The design planned a third-pass adjudication of their 26 disagreements; it was not done, and they count as "not needed", which is conservative for every system. *Timeline:* split + whole was designed after the ToolLens result (Section 4.5) and before this design; without version control, this order rests on our records and file dates. One of the 10 no-tool requests (H01, posting to X) got a "needed" tool from one judge only, so it stays a no-tool request; the other 40 requests are answerable.

## 3. Metrics and systems
**Capability recall@k** (main metric, k = 10): for request q with needed abilities C_q, capR@k(q) = |{c in C_q : some tool t in the top k has rel(q, t) = 2 and ability(q, t) = c}| / |C_q|, the share of needed abilities covered. It matches a fixed tool budget and does not reward a second tool for an ability already covered, so one server filling the top 10 directly lowers the score. Each needed tool carries one ability label, so a tool that could serve two abilities counts for one. **Significance:** two-sided paired randomization test (100,000 sign flips) against BM25 on the same requests, so differences between easy and hard requests cancel out; a result counts only if p < 0.05 / 13 ≈ 0.0038 (Bonferroni). On development the 13 tests were run before split + whole existed and include the two informed splitters (4.3); on held-out there are 12 tests, so the threshold is slightly conservative. The two primary held-out comparisons (split and split + whole, each vs hybrid; Section 2.3) were fixed in advance, and the design set no correction for them; corrected for 2 comparisons (0.025), both remain significant.

**Systems (13).** *Baseline:* BM25 (k1 = 1.2, b = 0.75) over server name, tool name and description, with camelCase and snake_case split. *Tool side:* + Porter stemming; + the server summary appended to every tool (like anchor text: context written about the tool, not by it); + at most 2 tools per server in the ranking. *Dense and hybrid:* bge-small-en-v1.5 embeddings with and without server text; hybrid = RRF (K = 60) of BM25 with server text and dense with server text; hybrid with the per-server cap. *Query side:* + a hand-built thesaurus (user words to tool words; written after seeing BM25 failures, so optimistic); + RM3 (feedback settings chosen by 5-fold cross-validation, frozen for held-out); **split request**: an LLM (Claude Haiku 5.5, fresh context, seeing only the request texts; prompt in Appendix A) writes one short sub-query per tool the request needs; each sub-query is ranked separately (BM25, or hybrid) and the rankings are fused with RRF; **split + whole request**: the same, plus the whole request as two more rankings (BM25 and dense) in the fusion. A control added afterwards, concat (Section 4.4, not one of the 13), joins the same sub-queries into one query and ranks it once with the hybrid.

## 4. Results
Figure 1 shows every system on both MCP sets: only splitting with hybrid retrieval (and split + whole on held-out) beats BM25 after the Bonferroni correction (development 0.60 to 0.94; held-out 0.51 to 0.71 and 0.75). Splitting with BM25 alone is not significant on held-out (p = 0.11). Appendix C lists every system on every metric and by request type; Appendix D gives ten sample requests with narratives and judged tools (all 75 are in the repository).

![Figure 1](results/fig1_systems.png)

**Figure 1.** Every system on (a) the development set and (b) the held-out set. x-axis: capability recall@10 (mean over requests); each line is a 95% bootstrap confidence interval; the dashed line is BM25. Filled dot = better than BM25 with p < 0.0038 (paired randomization test, Bonferroni for 13 tests); hollow = not significant. Colour = which side of retrieval the system changes.

### 4.1 Document-side expansion moves recall between request types, not up
Server text helps when the request names a product the tool text lacks: single requests go from 0.80 to 0.90, which is one request (Q12 "spend on AWS": the cost tool moves from rank 19 to 2), and vague requests from 0.20 to 0.40, also one request (Q10 "help me remember what we decided about pricing": the Memory server's tools never say "remember", but its summary does). But every tool of a server shares the same summary, so a server that matches lifts *all* of its tools (the sibling flood): for Q18 (bitcoin price + Discord) all 10 results are Discord tools, and for Q20 all 10 are Stripe tools. Multi-ability requests drop from 0.60 to 0.45, and the overall score stays flat (0.60 to 0.62, p = 1.0; Figure 2). Capping each server at 2 tools fixes Q16 and Q20 but breaks Q02, Q08 and Q10, where the needed tool is a server's third-best match (net 0.56). A flood of one ability from *different* servers (six crypto-price servers filling Q18 in dense retrieval) is not touched by a server cap. Stemming alone changes nothing. Splitting tool names (part of the baseline) adds +0.08 over unsplit names on development and +0.05 on held-out (p = 0.12 and 0.22; the unsplit run was not pooled, so its score is a lower bound, judged@10 0.82; Appendix C).

![Figure 2](results/fig2_by_type.png)

**Figure 2.** Capability recall@10 by request type (development set; single n = 10, multi n = 10, vague n = 5). Server text raises single and vague requests but lowers multi-ability ones; splitting raises multi and vague. With 5 vague requests, that group moves in steps of 0.2.

### 4.2 Dense and hybrid retrieval: different failures, same average
Dense retrieval with server text ties BM25 (0.60) and hybrid reaches 0.62. They fail on different requests: dense finds Q03's tool (`query`, which never says "table") but loses the product name in Q01 ("my drive" retrieves Monday.com documents). Fusing two rankings that each miss a different ability does not bring the missing ability into the top 10.

### 4.3 Query side: LLM-written sub-queries beat adding words
RM3 hurts (0.60 to 0.50; 4 requests worse, none better): tool documents are short, so the top feedback documents are often wrong and their words become noise (Q10's expansion added "telegram", "stripe", "tinybird"). The thesaurus helps (0.76, p = 0.078) but is an optimistic upper bound for word-level expansion. Splitting helps most (0.94; vs BM25, 11 requests better, 1 worse; p = 0.003 vs BM25, p = 0.007 vs hybrid). Each sub-query names one action in tool words ("send a message to a discord channel"), and each ability also gets its own ranking before fusion; the control in 4.4 shows that most of the gain comes from the wording. Vague requests go from 0.20 to 1.00 because the LLM adds abilities the request never names (Q23 "trip to Tokyo" becomes hotels and weather). The one loss (Q17) comes from an unbalanced split: two of three sub-queries were about the calendar, which pushed the email tool to rank 22. An informed splitter (the model that wrote the narratives; an upper bound, not a fair system) reaches 1.00, so the blind splitter loses little. Adding the whole request back costs on development (0.94 to 0.84; multi-ability 0.95 to 0.70), because the whole-request rankings again favour one server.

### 4.4 Held-out test set: the gain replicates at about half the size
On the held-out set (Figure 1, right), split vs hybrid is +0.15 (95% CI [+0.05, +0.25]; 14 requests better, 4 worse; p = 0.006), and split + whole vs hybrid is +0.19 ([+0.10, +0.28]; 14 better, 0 worse; p = 0.0001). The gain is about half the development gain (+0.15 vs +0.32). This fits optimism from building the systems on development, but the held-out requests are also harder (see below), so we cannot separate the two. Against the strongest whole-request system on held-out, dense + server text (0.615; a comparison not fixed in advance), split + whole still gains +0.13 ([+0.06, +0.21]; 11 better, 0 worse; p = 0.0007), while split alone does not reach significance (+0.09, p = 0.058). The conclusions are the same under each judge alone and under the strict and lenient label sets. By number of abilities (Figure 3), splitting helps most for 1 or 2 abilities (0.80 to 1.00; 0.55 to 0.85) and less for 3 or more. There, 10 of the 20 requests include an ability for which no pooled tool was judged needed, which caps every system's score.

**Words or separate rankings?** Splitting is the only system that calls an LLM at query time. A control added after all other results (`src/concat_control.py`; not one of the 13 tests) joins the same blind sub-queries into one query and ranks it once with the same retrievers: the same words, one ranking. It reaches 0.88 on development (split 0.94; 0 requests better, 3 worse, p = 0.25; multi-ability 0.80 vs 0.95) and 0.778 on held-out (split 0.708, +0.07, 13 better, 5 worse, p = 0.098; +0.22 over the hybrid, 19 better, 0 worse, p < 0.0001). The 70 pairs that only this control retrieved were labelled blind, in a fresh context, by the original judge models (`src/concat_judge_prep.py`); the two judges agree on "needed?" for all 70. Most of the gain therefore comes from the LLM's tool-like wording (the prompt asks for "the words a tool description would use"); separate rankings add a little on multi-ability development requests, where they stop the flood. The control cannot separate the abilities the LLM adds (Q23), since the joined query contains them too.

![Figure 3](results/fig3_heldout.png)

**Figure 3.** Held-out set. (a) Capability recall@10 by the number of abilities a request needs. (b) Per-request change of split + whole against the whole-request hybrid (x-axis: change; y-axis: number of requests); no request gets worse.

### 4.5 External check: the gain does not replicate on ToolLens
To check whether the gain is specific to our collection, we ran the same retrievers and the same blind splitting prompt on ToolLens (COLT's test split: 464 API tools; a random sample of 300 requests, 224 of which need 3 tools), with the dataset's own labels. Since each ToolLens ability is one tool, recall@10 equals capability recall@10.

| Capability recall@10 | MCP development (25) | MCP held-out (40) | ToolLens (300) |
|---|---|---|---|
| Hybrid (whole request) | 0.62 | 0.56 | 0.47 |
| Split request | 0.94 | 0.71 | **0.36** |
| Split + whole request | 0.84 | **0.75** | 0.46 |

On ToolLens, splitting hurts: 0.466 to 0.359 (−0.107, 95% CI [−0.136, −0.078]; 26 requests better, 106 worse; p < 0.0001). The per-request histograms (Figure 4) show that this is not a few outliers. What we checked about why:

- **Rewriting drops the tools' own words.** ToolLens requests contain the tools' parameter vocabulary ("conception date", "menstrual cycle length", "IATA code"); the splitter rewrites them into generic actions ("calculate fertile window"), and the needed tools fall from ranks 1–4 to 11–40. Within ToolLens, the more request words occur in the needed tools' text, the more splitting hurts (by overlap tercile: −0.06, −0.08, −0.19; Spearman ρ = −0.30). The same holds on our MCP set (gain +0.54 in the low-overlap half vs +0.05 in the high-overlap half).
- **But word overlap does not explain the difference between the collections**: on average 0.35 of request words occur in the needed tools' text on our MCP set vs 0.27 on ToolLens, so splitting helps on the collection with *more* overlap. This explanation is rejected at the collection level.
- **Both parts hurt.** The joined-query control (4.4) scores 0.421: below the hybrid (−0.046, p = 0.001) and above split (+0.062, p < 0.0001), so on ToolLens both the rewording and the separate rankings cost recall.
- Not tested: (a) on our MCP set, requests, abilities, labels and splits all come from one model family, which may share one way of breaking a task into abilities; ToolLens requests and labels do not, which fits the reversal (Section 7); (b) ToolLens tools also index parameter and return-schema fields (median 37 words of indexed text vs 9 for MCP; descriptions alone 8 vs 7), which makes whole-request matching easier. Numbers in this list: `src/toollens_analysis.py`, `results/toollens_analysis.txt`.

Keeping the whole request in the fusion (designed after seeing this result, with no tuning) is never worse than the hybrid: on ToolLens −0.002 (CI [−0.026, +0.022], p = 0.92), on the development set +0.22 (7 better, 0 worse, p = 0.016), and on the held-out set it is the best of the 13 planned systems.

![Figure 4](results/fig4_per_query.png)

**Figure 4.** Per-request change against the whole-request hybrid (x-axis: change in capability recall@10; y-axis: number of requests). (a, b) Split only. On MCP 12 requests improve and 1 gets worse; on ToolLens 26 improve and 106 get worse. (c, d) Split + whole. On MCP 7 better and 0 worse; on ToolLens 39 better and 43 worse, net −0.002: adding the whole request back balances the losses rather than removing them.

### 4.6 Requests that no tool can serve
Every system returns 10 tools for each of the 10 held-out requests that no tool can serve. Can a score flag them? BM25's raw top-1 score does reasonably well (AUROC 0.82, 95% CI [0.68, 0.94]; 0.88 [0.78, 0.96] with server text), dense less so (0.73–0.76, CIs reaching down to 0.54). The top-1 fused RRF score, the sum of 1/(60 + rank), does not: hybrid 0.47 [0.29, 0.66]; split + whole 0.59 [0.36, 0.79], and 0.29 once divided by the number of fused rankings, which grows with the number of sub-queries (`heldout/results/abstain_rrf.txt`). With only 10 no-tool requests these intervals are wide. The systems with the best recall are therefore the ones whose score cannot abstain. Keeping a raw-score check next to the fused ranking is an obvious fix that we did not test.

## 5. Error analysis
A failure is a needed ability with no label-2 tool in the top 10. 24 (request, ability) pairs fail in at least one of five representative runs (`results/error_analysis.md`).

| Category | n | Example | Fixed by |
|---|---|---|---|
| Vocabulary mismatch | 9 | Q06 "file a bug" vs "create issue" | splitting 9/9, thesaurus 5/9, server text 4/9 |
| One server fills the list | 4 | Q18: 10/10 Discord | splitting 4/4; cap partly |
| One ability fills the list | 3 | Q16: PR tools hide CI tools | splitting 3/3 |
| Ability never named (vague) | 3 | Q23 trip → hotels, weather | splitting 3/3 |
| Dense loses the product name | 3 | Q01 "my drive" → Monday.com | BM25 runs |
| Underspecified tool | 1 | Q03: `query` never says "table" | dense only |
| Unbalanced split | 1 | Q17: email tool at rank 22 | none |

## 6. Discussion
Document-side text helps when the request names a *product* that the tool text lacks. It cannot help when the request names an *outcome* ("finances", "trip") instead of an action, and on multi-ability requests it amplifies whichever server matches best. Only LLM-written sub-queries raise capability recall on multi-ability and vague requests, and the control in 4.4 shows that this comes mostly from their wording, not from giving each ability its own ranking. For agent builders, ToolLens narrows this: LLM rewriting helps when requests describe goals in the user's words over short tool descriptions, but when requests already contain the tools' own terms, rewriting throws that signal away. Keeping the whole request as one more ranking was never worse than the hybrid on any collection, so it is the safer default. The method lesson: a result that was significant on one collection (p = 0.003) halved on a held-out set and reversed on another collection, so small self-built test sets need an external check before a claim is generalized.

## 7. Limitations
- **One model family in every role.** Claude drafted Q07–Q25 and their abilities (Opus 5.5), wrote the held-out requests and abilities (Sonnet 5.5), judged them (Sonnet 5.5 and Opus 5.5; the second development judge was Sonnet 5.5), and split the requests (Haiku 5.5). The ability list is both the metric's denominator and what the splitter tries to recover, so habits shared within one model family may inflate the splitting gain; the ToolLens reversal is consistent with this. The human check in Section 2.3 tests only the labels, by one labeller who also wrote the labelling rule; a splitter from another model family and human-written requests and abilities are the checks we did not run.
- Requests are LLM-written from the server list, so they may be more tool-like than real user requests; only 5 development requests are vague. On development, human label checking covers round 1 and the 15 decisive disagreements only; some held-out abilities have no needed tool in the pool.
- Baselines: one small dense model; no cross-encoder or LLM reranker, no natural LLM rewrite of the whole request (the joined-query control in 4.4 is the closest), and no re-implementation of COLT or Re-Invoke.
- Pool depth is 10; the corpus leans towards developer and data tools.
- Power: with 40 held-out requests, a paired difference of about 0.10 to 0.17 is needed for 80% power at p < 0.05, so "not significant" means no large effect, not no effect (dense + server text, +0.10 over BM25 on held-out, p = 0.10, may be real).

## 8. Conclusion
On MCP tools, making the top 10 cover every needed ability is mainly a query-side problem. Adding text to tools, dense retrieval and hybrid retrieval move recall between request types without a detectable overall gain; an LLM rewrite into one tool-worded sub-query per ability does, mostly through the wording rather than the separate searches, on the development set and on a held-out set fixed in advance, and keeping the whole request in the fusion makes it safe on a collection where splitting alone fails. Two open problems follow: why LLM rewriting reverses on ToolLens, and how to let a fused retriever say that no tool fits.

## References
- Abdul-Jaleel, N., Allan, J., Croft, W. B., et al. 2004. UMass at TREC 2004: Novelty and HARD. *TREC 2004*.
- Agrawal, R., Gollapudi, S., Halverson, A., Ieong, S. 2009. Diversifying Search Results. *WSDM 2009*.
- Chen, Y., Yoon, J., Sachan, D. S., Wang, Q., Cohen-Addad, V., Bateni, M., Lee, C.-Y., Pfister, T. 2024. Re-Invoke: Tool Invocation Rewriting for Zero-Shot Tool Retrieval. *Findings of EMNLP 2024*.
- Cormack, G. V., Clarke, C. L. A., Büttcher, S. 2009. Reciprocal Rank Fusion Outperforms Condorcet and Individual Rank Learning Methods. *SIGIR 2009*.
- Dai, Z., Callan, J. 2020. Context-Aware Term Weighting for First Stage Passage Retrieval. *SIGIR 2020*.
- Fei, X., Zheng, X., Feng, H. 2025. MCP-Zero: Active Tool Discovery for Autonomous LLM Agents. arXiv:2506.01056.
- Nogueira, R., Yang, W., Lin, J., Cho, K. 2019. Document Expansion by Query Prediction. arXiv:1904.08375.
- Qu, C., Dai, S., Wei, X., Cai, H., Wang, S., Yin, D., Xu, J., Wen, J.-R. 2024. Towards Completeness-Oriented Tool Retrieval for Large Language Models. *CIKM 2024*.
- Qin, Y., Liang, S., Ye, Y., et al. 2024. ToolLLM: Facilitating Large Language Models to Master 16000+ Real-world APIs. *ICLR 2024*.
- Robertson, S., Zaragoza, H. 2009. The Probabilistic Relevance Framework: BM25 and Beyond. *Foundations and Trends in IR* 3(4).
- Santos, R. L. T., Macdonald, C., Ounis, I. 2010. Exploiting Query Reformulations for Web Search Result Diversification. *WWW 2010*.
- Xiao, S., Liu, Z., Zhang, P., Muennighoff, N. 2023. C-Pack: Packaged Resources To Advance General Chinese Embedding. arXiv:2309.07597.
- Zhai, C. X., Cohen, W. W., Lafferty, J. 2003. Beyond Independent Relevance: Methods and Evaluation Metrics for Subtopic Retrieval. *SIGIR 2003*.

## Appendix A: development requests
Splitting prompt (all splitters): "An agent must pick tools for this request. Split it into one short search query per tool the agent will need, in the words a tool description would use (verbs like create/list/send/search + object). If one tool is enough, give one rewritten query. Output one query per line." Blind splits: Claude Haiku 5.5; informed splits: Claude Opus 5.5; other roles in Section 7.

| ID | Type | Request |
|---|---|---|
| Q01 | single | find the Q3 planning doc I saved in my drive last week |
| Q02 | single | what will the weather be in Boston tomorrow |
| Q03 | single | show me which tables exist in our postgres database |
| Q04 | single | search the web for recent news about MCP security problems |
| Q05 | single | find recent research papers about dense retrieval |
| Q06 | multi | file a bug for this crash and notify the team on slack |
| Q07 | multi | pull last month's sales numbers from our database and put them in a spreadsheet |
| Q08 | multi | read the latest emails from my manager and add any meetings to my calendar |
| Q09 | multi | take a screenshot of our homepage and post it in the team chat |
| Q10 | vague | help me remember what we decided about pricing |
| Q11 | single | translate this paragraph into Japanese |
| Q12 | single | how much did we spend on AWS last month |
| Q13 | single | get driving directions from Boston to New York |
| Q14 | single | which of our kubernetes pods are crashing |
| Q15 | single | convert this pdf into markdown |
| Q16 | multi | check why the CI build failed on our repo and open a pull request with the fix |
| Q17 | multi | find a free slot on my calendar next week and email the client an invite |
| Q18 | multi | look up the current bitcoin price and post it to our discord channel |
| Q19 | multi | save the content of this web page into my obsidian notes |
| Q20 | multi | create a stripe invoice for this customer and add a follow-up task to my todo list |
| Q21 | multi | find new errors in sentry and open a linear ticket for each one |
| Q22 | vague | something is wrong with our website, it's really slow |
| Q23 | vague | help me get ready for my trip to Tokyo |
| Q24 | vague | how are our finances looking this month |
| Q25 | vague | I need a picture for my blog post |

## Appendix B: held-out requests
Written by a separate model before any system was run (`heldout/data/queries_raw.tsv`). Abilities = number of needed abilities; 0 = no tool in the catalogue can serve it.

| ID | Abilities | Request |
|---|---|---|
| H01 | 0 | Post a tweet on X announcing our v2.0 release and include the changelog link. |
| H02 | 0 | Can you order me a large pepperoni pizza from Domino's to be delivered at 7pm tonight? |
| H03 | 0 | I need to get across the city tomorrow morning and don't want to drive, can you get someone to pick me up? |
| H04 | 0 | Create a new page in my Notion workspace called Q1 Roadmap and add a checklist of milestones. |
| H05 | 0 | Play my Discover Weekly playlist on Spotify and turn the volume down a bit. |
| H06 | 0 | I need to sort out my taxes for this year, can you file them for me? |
| H07 | 0 | Book a round-trip flight from Boston to Hong Kong leaving December 20 and returning January 5, cheapest economy fare. |
| H08 | 0 | Reply to the WhatsApp message from my mum and tell her I'll be home late tonight. |
| H09 | 0 | Our website feels really slow for visitors in Asia, can you flush the CDN cache and fix it? |
| H10 | 0 | Trigger the Jenkins nightly-build job for the payments service and tell me when it finishes green. |
| H11 | 1 | Use Open-Meteo to get the three-day forecast for Hong Kong. |
| H12 | 1 | What time is it in Hong Kong when it's 3pm Friday in New York? I need to tell my manager. |
| H13 | 1 | Our nightly data jobs keep failing and I can't tell which ones broke or since when. |
| H14 | 1 | Create a Linear issue titled 'Login page returns 500 on Safari' and put it in the Web team's backlog. |
| H15 | 1 | Add a reminder in Todoist to renew my passport before March. |
| H16 | 1 | I'd like to know whether huge crypto transfers have been happening lately. |
| H17 | 1 | Search arXiv for recent papers on evaluating retrieval-augmented generation. |
| H18 | 1 | Turn quarterly sales of 12, 18, 15 and 22 into a bar chart image I can drop into my slides. |
| H19 | 1 | I'm driving to a big US national park this weekend, is anything closed or dangerous there? |
| H20 | 1 | List the Docker containers currently running on my machine. |
| H21 | 2 | Get the failure logs for the latest failed CircleCI pipeline on my backend repo and file a Linear issue summarizing the error. |
| H22 | 2 | Find a free slot tomorrow afternoon on my Google Calendar and set up a 30-minute catch-up with Sam. |
| H23 | 2 | Customers say checkout keeps breaking; find out what errors are happening and let the team know in chat. |
| H24 | 2 | Scrape the pricing page at example.com/pricing with Firecrawl and save the plans as new rows in my Airtable base. |
| H25 | 2 | Grab Apple's revenue for the last four years and draw a line chart of it. |
| H26 | 2 | I want to remember the main points of this online article so I stop forgetting them. |
| H27 | 2 | Query our Neon Postgres database for users who signed up this week, then write the count into a Google Sheets tab called Weekly Signups. |
| H28 | 2 | Translate this release note into Japanese and email it to tokyo-team@acme.com. |
| H29 | 2 | Help me find the quickest way from Amsterdam Centraal to Utrecht tomorrow and tell me whether it will rain. |
| H30 | 2 | List my past-due Stripe subscriptions and send a Slack message to #finance with the customer names. |
| H31 | 3 | Find pods crashing in the production namespace, grab their logs, and create a Jira ticket with what you find. |
| H32 | 3 | Find good Italian restaurants near Fenway, see how long the walk is from my hotel, and put dinner at 7 on my calendar. |
| H33 | 3 | Something on our servers seems to be spiking; check the numbers and logs and send a ping to my phone with what you find. |
| H34 | 3 | Pull Nvidia's latest earnings call transcript and its last 30 days of stock prices, then save a note about both in my Obsidian vault. |
| H35 | 3 | Take the lecture PDF in my S3 bucket, turn it into text, and make Anki flashcards out of it for my exam. |
| H36 | 3 | I'd like a picture of how our landing page looks right now, a shareable link for it, and a heads-up to the design folks. |
| H37 | 3 | Check the latest GitHub Actions run for my repo, pull the logs of the failing job, and post a summary in the Slack #ci channel. |
| H38 | 3 | Find a cheap Airbnb in Lisbon for next month, check the weather there, and add the trip to my Apple Calendar. |
| H39 | 3 | Work out how much my cloud bill went up this month, find what's responsible, and write it up in a document my boss can read. |
| H40 | 3 | Search Exa for recent articles on vector databases, extract the text of the top three pages with Tavily, and save a summary in Basic Memory. |
| H41 | 4 | Pull this week's orders from Shopify, total the revenue with the calculator, put the rows in a Google Sheet, and email the sheet link to my accountant. |
| H42 | 4 | Go through today's messages in #bugs on Slack, make a Linear ticket for each real bug, reply in the thread with the link, and remind me tomorrow in Todoist. |
| H43 | 4 | I want to plan a week in Lisbon: somewhere to sleep, how far things are from each other, things worth seeing, and all of it written up in a doc. |
| H44 | 4 | Take a screenshot of our competitor's pricing page, scrape its text with Firecrawl, compare with our plans in Airtable, and message the result on Telegram. |
| H45 | 4 | Take my latest Strava runs, work out my average pace, make a chart of it, and drop it into a note in Obsidian. |
| H46 | 5 | Something's wrong in production: find the errors, check the numbers, see what changed recently in the code, open a ticket, and warn the team. |
| H47 | 5 | Find arXiv papers on dense retrieval, get BibTeX entries from DBLP, write notes in Obsidian, make Anki cards from the key ideas, and add a Google Task to read them. |
| H48 | 5 | A customer says they were charged twice. Find the charge in Stripe, refund the duplicate, check their HubSpot contact, email an apology, and add a follow-up to Todoist. |
| H49 | 5 | I want to turn that talk I watched on YouTube into a short narrated slideshow video and get a link I can share. |
| H50 | 5 | Query last month's refunds from our Snowflake warehouse, chart them by day with QuickChart, upload the chart to Gyazo, send the link on Telegram, and create a ClickUp review task. |

Narratives and ability lists: `heldout/data/queries_raw.tsv`; splits: `data/decomp_blind.tsv`, `heldout/data/decomp_blind.tsv`. Reproduce: `python src/run_bm25.py`, `run_dense.py`, `fusion.py`, `run_qexp.py`, `run_decomp.py`, `evaluate.py`, `significance.py`; held-out: `python heldout/src/analyze_heldout.py`; figures: `python src/figures.py`.

## Appendix C: every system on every metric
Means over the 25 development requests (Dev) and the 40 answerable held-out requests (HO). capR@k = capability recall@k; R@10 = recall of label-2 tools; nDCG@10 uses gains 2^rel − 1. Labels: the final label sets, including the 70 blindly labelled pairs that only the concat control retrieved; these pairs were in no other run's top 10, so they change no other system's capR@k, only the R@10 and nDCG@10 denominators. "BM25, tool names not split" is the name-splitting ablation (`src/name_split_ablation.py`): it keeps `create_issue` and `listTables` as single tokens; it was run after pooling, so its unlabelled results count as not needed (judged@10 0.83 dev, 0.82 held-out) and its scores are lower bounds. Scripts: `src/appendix_table.py`, `results/name_split.txt`.

| System | Dev capR@5 | Dev capR@10 | Dev R@10 | Dev nDCG@10 | HO capR@5 | HO capR@10 | HO R@10 | HO nDCG@10 |
|---|---|---|---|---|---|---|---|---|
| BM25, tool names not split | 0.440 | 0.520 | 0.324 | 0.308 | 0.363 | 0.468 | 0.385 | 0.313 |
| BM25 (baseline) | 0.500 | 0.600 | 0.360 | 0.329 | 0.354 | 0.513 | 0.462 | 0.362 |
| + stemming | 0.500 | 0.600 | 0.349 | 0.312 | 0.347 | 0.520 | 0.441 | 0.343 |
| + server text | 0.480 | 0.620 | 0.350 | 0.321 | 0.426 | 0.502 | 0.455 | 0.384 |
| + server text, max 2/server | 0.420 | 0.560 | 0.310 | 0.309 | 0.348 | 0.418 | 0.356 | 0.346 |
| Dense (bge-small) | 0.460 | 0.540 | 0.329 | 0.358 | 0.355 | 0.470 | 0.440 | 0.384 |
| Dense + server text | 0.500 | 0.600 | 0.404 | 0.379 | 0.467 | 0.615 | 0.586 | 0.490 |
| Hybrid (BM25 + dense, RRF) | 0.560 | 0.620 | 0.378 | 0.386 | 0.442 | 0.558 | 0.526 | 0.463 |
| Hybrid, max 2/server | 0.540 | 0.620 | 0.328 | 0.381 | 0.448 | 0.545 | 0.485 | 0.447 |
| + thesaurus | 0.680 | 0.760 | 0.408 | 0.398 | 0.363 | 0.541 | 0.456 | 0.363 |
| + RM3 | 0.460 | 0.500 | 0.301 | 0.312 | 0.349 | 0.418 | 0.394 | 0.342 |
| Split request (BM25) | 0.800 | 0.900 | 0.573 | 0.550 | 0.498 | 0.610 | 0.596 | 0.543 |
| Split request (hybrid) | 0.880 | 0.940 | 0.617 | 0.584 | 0.561 | 0.708 | 0.669 | 0.574 |
| Split + whole request | 0.740 | 0.840 | 0.565 | 0.540 | 0.550 | 0.745 | 0.704 | 0.602 |
| Concat control (not one of the 13) | 0.840 | 0.880 | 0.627 | 0.636 | 0.650 | 0.778 | 0.773 | 0.665 |

Development set by request type (single n = 10, multi n = 10, vague n = 5):

| System | capR@5 single | capR@5 multi | capR@5 vague | capR@10 single | capR@10 multi | capR@10 vague | R@10 single | R@10 multi | R@10 vague |
|---|---|---|---|---|---|---|---|---|---|
| BM25, tool names not split | 0.70 | 0.30 | 0.20 | 0.80 | 0.40 | 0.20 | 0.58 | 0.22 | 0.02 |
| BM25 (baseline) | 0.80 | 0.35 | 0.20 | 0.80 | 0.60 | 0.20 | 0.59 | 0.30 | 0.02 |
| + stemming | 0.80 | 0.35 | 0.20 | 0.80 | 0.60 | 0.20 | 0.53 | 0.33 | 0.02 |
| + server text | 0.70 | 0.30 | 0.40 | 0.90 | 0.45 | 0.40 | 0.55 | 0.29 | 0.07 |
| + server text, max 2/server | 0.60 | 0.35 | 0.20 | 0.80 | 0.50 | 0.20 | 0.48 | 0.29 | 0.02 |
| Dense (bge-small) | 0.70 | 0.35 | 0.20 | 0.80 | 0.45 | 0.20 | 0.59 | 0.21 | 0.04 |
| Dense + server text | 0.70 | 0.45 | 0.20 | 0.80 | 0.55 | 0.30 | 0.70 | 0.27 | 0.07 |
| Hybrid (BM25 + dense, RRF) | 0.80 | 0.50 | 0.20 | 0.90 | 0.55 | 0.20 | 0.60 | 0.33 | 0.02 |
| Hybrid, max 2/server | 0.70 | 0.55 | 0.20 | 0.80 | 0.65 | 0.20 | 0.50 | 0.31 | 0.02 |
| + thesaurus | 0.90 | 0.60 | 0.40 | 0.90 | 0.70 | 0.60 | 0.64 | 0.33 | 0.09 |
| + RM3 | 0.80 | 0.25 | 0.20 | 0.80 | 0.35 | 0.20 | 0.56 | 0.18 | 0.02 |
| Split request (BM25) | 0.90 | 0.75 | 0.70 | 0.90 | 0.90 | 0.90 | 0.72 | 0.53 | 0.38 |
| Split request (hybrid) | 0.90 | 0.80 | 1.00 | 0.90 | 0.95 | 1.00 | 0.77 | 0.56 | 0.44 |
| Split + whole request | 0.90 | 0.60 | 0.70 | 1.00 | 0.70 | 0.80 | 0.88 | 0.42 | 0.24 |
| Concat control (not one of the 13) | 0.90 | 0.70 | 1.00 | 0.90 | 0.80 | 1.00 | 0.77 | 0.51 | 0.59 |

## Appendix D: sample requests, narratives and judged tools
Ten representative requests (development: single, multi and vague; held-out: 0, 1, 2, 3 and 5 abilities), each with its abilities, narrative and judged example tools from the final labels: one needed tool per ability (up to three), one partial tool, and the two highest-ranked BM25 results judged not relevant. Tool text is shortened. All 75 requests in the same format: `results/appendix_examples.md` (<https://github.com/hans2001/tool-retrieval-cs6200/blob/main/results/appendix_examples.md>), generated by `src/appendix_examples.py`; full labels: `data/qrels_draft.tsv`, `heldout/data/labelsA_*.tsv`, `labelsB_*.tsv`.

### D.1 Development requests (5 of 25)

**Q01** (single) find the Q3 planning doc I saved in my drive last week  
*Abilities:* C1 search files in cloud storage  
*Narrative:* The user wants the agent to find a "Q3 planning doc" saved last week. “My drive” most likely means Google Drive (“My Drive” is its root folder). Relevant: tools that search or list files in Google Drive, ideally by name or modified date. Not relevant: tools for other storage (local disk, other doc apps), and tools that run commands or write/delete data.  
*Needed (2):* Google Drive: `search` ("Search for files in Google Drive") [C1]  
*Partial (1):* Google Sheets: `list_spreadsheets` ("Lists spreadsheets in the configured Drive folder (Service Account)…") [C1]  
*Not relevant (0), ranked high by BM25:* AWS Athena: `list_saved_queries` ("List all saved (named) queries in Athena"); Google Calendar: `find_free_time` ("Find available time slots in the calendar")

**Q03** (single) show me which tables exist in our postgres database  
*Abilities:* C1 list database tables  
*Narrative:* The user wants the agent to return a full list of table names in their Postgres database. Tools that can get table names from a Postgres database are relevant; tools for other databases, or tools that return something other than table names, are not.  
*Needed (2):* PostgreSQL: `query` ("Execute read-only SQL queries against the connected database") [C1]  
*Partial (1):* Azure: `List and query databases` ("Lists and queries databases within an Azure Database for PostgreSQL -…") [C1]  
*Not relevant (0), ranked high by BM25:* Azure: `List tables in a Kusto database` ("Lists tables within a Kusto database."); ClickHouse: `list_tables` ("List all tables in a database.")

**Q07** (multi) pull last month's sales numbers from our database and put them in a spreadsheet  
*Abilities:* C1 run SQL query; C2 write spreadsheet rows  
*Narrative:* The user wants last month's sales data copied from a company database into a spreadsheet, so the agent needs both a tool that runs a read query on a SQL database and a tool that writes rows into a spreadsheet. Tools that only create or share a spreadsheet help with setup but don't move the data. Tools for unrelated "monthly" data are not relevant.  
*Needed (2):* ClickHouse: `run_select_query` ("Execute SQL queries on your ClickHouse cluster.") [C1]; Google Sheets: `add_rows` ("Appends rows to the end of a sheet (after the last row with data).") [C2]  
*Partial (1):* Couchbase: `run_sqlpp_query` ("Run a SQL++ query on a specified scope. The `READ_ONLY_QUERY_MODE`…") [C1]  
*Not relevant (0), ranked high by BM25:* Chess.com: `get_player_games_by_month` ("Get a player's games for a specific month from Chess.com"); Okta: `get_user_last_location` ("Retrieves the last known location and login information for a user…")

**Q22** (vague) something is wrong with our website, it's really slow  
*Abilities:* C1 look at monitoring data (metrics, traces, logs, problems) for a web service.  
*Narrative:* The user doesn't name a tool; the agent needs observability data to find why the site is slow. Relevant: tools that query performance metrics, traces, logs, or detected problems of a running service (Datadog, Grafana, Dynatrace, Raygun, Logfire...). Tools that test or build code, or check other kinds of "speed", are not relevant.  
*Needed (2):* Dynatrace: `list_problems` ("Lists problem details from your services, such as Kubernetes.") [C1]  
*Partial (1):* Azure: `Query logs using KQL` ("Queries logs using KQL.") [C1]  
*Not relevant (0), ranked high by BM25:* ScreenshotOne: `render-website-screenshot` ("Render a screenshot of a website and returns it as an image."); Momento: `set` ("Sets the value in cache with a given Time To Live (TTL) seconds. If a…")

**Q23** (vague) help me get ready for my trip to Tokyo  
*Abilities:* C1 find a place to stay or plan the trip, C2 check the weather at the destination.  
*Narrative:* Underspecified trip help. Relevant: tools that search lodging or travel plans/places (C1) and tools that return a weather forecast for a city and dates (C2). Travel tools tied to another country (Dutch trains) and generic web search are partial at most.  
*Needed (2):* Airbnb: `airbnb_search` ("Search for Airbnb listings") [C1]; mcp_weather: `get_weather_by_datetime_range` ("Retrieves weather information for a specified city between start and…") [C2]  
*Partial (1):* AWS: `Get Details for Specific Places` ("Get details for specific places by PlaceId.") [C1]  
*Not relevant (0), ranked high by BM25:* Telegram: `get_me` ("Get your user info."); Logfire: `get_logfire_records_schema` ("Get the OpenTelemetry schema to help with custom queries")

### D.2 Held-out requests (5 of 50)

**H01** (0 abilities) Post a tweet on X announcing our v2.0 release and include the changelog link.  
*Abilities:* none (NO-TOOL CHECK)  
*Narrative:* Needs posting to X/Twitter; no listed server publishes to X. Slack, Discord, Telegram and web scrapers are not relevant, so nothing in the catalogue fits.  
*Needed (2):* none (no tool in the catalogue can serve it)  
*Partial (1):* Graphlit: `Twitter/X` ("Sends notifications to Twitter/X.")  
*Not relevant (0), ranked high by BM25:* DevHub: `create_blog_post` ("Creates a new blog post. The content should be in HTML format and…"); Graphlit: `Twitter/X` ("Connects to Twitter/X to ingest tweets and media.")

**H12** (1 abilities) What time is it in Hong Kong when it's 3pm Friday in New York? I need to tell my manager.  
*Abilities:* C1 convert time between timezones  
*Narrative:* Timezone conversion; the Time server is relevant. Calendar tools are not needed.  
*Needed (2):* Time: `convert_time` ("Convert time between timezones.") [C1]  
*Partial (1):* Travel Planner: `getTimeZone` ("Get timezone information for a location")  
*Not relevant (0), ranked high by BM25:* Tinybird: `llms-tinybird-docs` ("Contains the whole Tinybird product documentation, so you can use it…"); lsp-mcp: `close_document` ("Closes a file in the LSP server when you're done working with it.")

**H29** (2 abilities) Help me find the quickest way from Amsterdam Centraal to Utrecht tomorrow and tell me whether it will rain.  
*Abilities:* C1 plan train journey; C2 check weather  
*Narrative:* Train journey planning with NS; weather lookup with mcp_weather. Google Maps is only partially relevant for the rail route.  
*Needed (2):* NS Travel Information: `Journey Planning` ("Finds optimal travel routes with transfers and real-time updates.") [C1]; mcp_weather: `get_weather_by_datetime_range` ("Retrieves weather information for a specified city between start and…") [C2]  
*Partial (1):* AWS: `Calculate Routes Between Locations` ("Calculate routes between locations with turn-by-turn directions.")  
*Not relevant (0), ranked high by BM25:* Bitrise: `me` ("Get info from the currently authenticated user account"); Telegram: `get_me` ("Get your user info.")

**H33** (3 abilities) Something on our servers seems to be spiking; check the numbers and logs and send a ping to my phone with what you find.  
*Abilities:* C1 check server metrics; C2 check logs; C3 send phone notification  
*Narrative:* Metrics query, log inspection and a push notification (Pushover). Datadog and Grafana cover metrics and logs; Slack is not a phone push.  
*Needed (2):* Dynatrace: `execute_dql` ("Executes DQL (Dynatrace Query Language) queries to fetch events or…") [C2]; Logfire: `arbitrary_query` ("Run custom SQL queries on your OpenTelemetry traces and metrics") [C1]; Pushover: `send` ("Sends a notification via Pushover.") [C3]  
*Partial (1):* Azure: `Query logs using KQL` ("Queries logs using KQL.")  
*Not relevant (0), ranked high by BM25:* QGIS: `ping` ("Simple ping command to check server connectivity"); Tinybird: `llms-tinybird-docs` ("Contains the whole Tinybird product documentation, so you can use it…")

**H46** (5 abilities) Something's wrong in production: find the errors, check the numbers, see what changed recently in the code, open a ticket, and warn the team.  
*Abilities:* C1 find recent errors; C2 check metrics; C3 check recent code changes; C4 open ticket; C5 alert team chat  
*Narrative:* Errors (Sentry), metrics (Prometheus or Datadog), commits (GitHub or Git), ticket (Atlassian), chat alert (Discord). Planning or database servers are not relevant.  
*Needed (2):* Dynatrace: `send_slack_message` ("Sends Slack messages using the Slack Connector.") [C5]; Grafana: `query_loki_logs` ("Query and retrieve logs using LogQL (either log or metric queries)") [C1]; Logfire: `arbitrary_query` ("Run custom SQL queries on your OpenTelemetry traces and metrics") [C2]  
*Partial (1):* Grafana: `find_slow_requests` ("Finds slow requests from the relevant tempo datasources")  
*Not relevant (0), ranked high by BM25:* code-executor: `check_installed_packages` ("Checks if packages are already installed in the environment."); Kubernetes and OpenShift: `pods_list_in_namespace` ("List all the Kubernetes pods in the specified namespace in the…")
