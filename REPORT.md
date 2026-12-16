# Tool Retrieval for LLM Agents: Does the Top 10 Cover Every Ability a Request Needs?

Chak Sing Ho (solo project) · CS6200 Fall 2026 · Final report

> Part 1 (Sections 1–8) answers the project questions; Part 2 gives sample requests with narratives and judged tools. Code, runs, all labels and all 75 requests: <https://github.com/hans2001/tool-retrieval-cs6200>.

**Summary.** An LLM agent can connect to thousands of tools but can load only about ten, so a retriever picks them first. We built a test collection of 2,797 MCP tools and 75 labelled requests and measured whether the top 10 covers every ability a request needs. Of the 13 retrievers, only those that use an LLM rewrite of the request (one short, tool-worded query per ability) are significantly better than BM25 on capability recall@10 after correcting for multiple comparisons; the usual fixes (adding text to tools, embeddings, hybrid retrieval) are not, though some have higher means. The gain holds on 40 new held-out requests: with the whole request kept, mean capability recall@10 rises from 0.56 to 0.75 (14 requests better, none worse) and the share of requests with every ability covered from 30% to 50%, but no system fully covers any request that needs four or five abilities. Joining the rewrites into one query keeps the gain, so it comes from the rewritten text, not from searching each ability separately. On four externally labelled datasets (ToolLens and three from ToolRet) the rewrite alone scores below the whole request on all four (ToolLens 0.47 → 0.36; one other also significant), while keeping the whole request in the fusion shows no measurable loss on any of them and is better on two (p < 0.05). None of the tested systems abstains: the fused scores of the best ones do not reliably flag requests that no tool can serve.

## 1. The task and why it matters
A user types one request to an LLM agent; a retriever ranks the available tools; the agent loads the top k (k = 5 or 10) and plans its calls with them. If a needed tool is not in the top k, the agent cannot do the task however good the model is, and nothing tells the user why. Loading every tool is not an option: the names, descriptions and parameter schemas of our 2,797 tools come to roughly 100,000 tokens, against a few hundred for a top-10 list. So retrieval sits in front of every tool call.

The task differs from document retrieval in three ways. (1) A request often needs several abilities ("pull last month's sales from our database and put them in a spreadsheet" needs a SQL tool *and* a spreadsheet tool), and the top k must cover all of them. (2) Tool text is short and generic: the median MCP tool description has 7 words, 514 tools have fewer than 5, and 13 tools are named just `search`. (3) Some requests should get no tool at all, because nothing in the catalogue can do them.

Prior work (COLT, Qu et al. 2024; Re-Invoke, Chen et al. 2024) asks for complementary tools and uses an LLM to split requests by intent, and reports average gains on LLM-generated benchmarks. What is new here: a test collection with ability-level labels and no-tool requests, a controlled comparison of tool-side and request-side expansion, a held-out replication fixed in advance, a control that separates the LLM's wording from separate rankings, and an external counter-example.

## 2. What the queries look like
Queries are natural-language tasks a person would type to an agent. The 25 development requests are 10 single-ability ("what will the weather be in Boston tomorrow"), 10 multi-ability ("find new errors in sentry and open a linear ticket for each one") and 5 vague requests that name a goal, not an action ("help me get ready for my trip to Tokyo"); they have 5–17 words (median 9). Each has a narrative and a list of needed abilities (C1, C2, ...), written before looking at any results. I wrote Q01–Q06; an LLM drafted Q07–Q25 from the server list and I reviewed them.

The 50 held-out requests were written by a separate model in a fresh context that saw only the server list: 10 each needing 0, 1, 2, 3 or 4–5 abilities, with phrasing rotating between precise, casual and vague; they are longer (9–30 words, median 19). The 10 that need 0 abilities ask for something no tool in the catalogue can do (posting to X, ordering a pizza, purging a CDN). All 75 requests are listed in the repository; Part 2 shows six with their narratives.

## 3. Relevant results: what counts, and how many
A result is a tool. Labels are graded: **2 = needed** (the tool, as described, can do one of the request's abilities), **1 = related or partial substitute**, **0 = not useful**, and every useful tool is tagged with the ability it covers. The tag lets interchangeable tools count once: two "send a Discord message" tools cover the same ability.

**Rule for 2 vs 1.** If the request names a product ("postgres", "slack"), a tool for that product is 2, and a tool that works only under a condition the request does not state is 1: a specific host (Neon or Azure for "our postgres database"), a third-party connector, or an ID or template the user did not give. If the request names no product ("the team chat"), any tool that can do the ability is 2. Tools are judged as described: a tool whose text is too brief to show what it does is not labelled needed, following the instructor's guidance; we never call tools to find out.

**How many.** A development request has a median of 4 needed tools (range 1 to 15), spread over 1–2 abilities; a held-out request needs 0–5 abilities, and an answerable one has a median of 4 needed tools in the pool (range 1–12). We label a pool: the union of the top 10 of every system (plus up to 8 keyword matches per ability on development), 1,180 development and 2,193 held-out pairs; unpooled tools count as 0.

**Who labelled, and how good the labels are.** I labelled the first 55 development rows; an LLM drafted the rest, and a second model in a fresh context, never seeing the draft, relabelled all 1,180 rows (kappa 0.88 on "needed?", 0.77 on 0/1/2; the judges never differ by two levels). I resolved by hand the 15 disagreements that could change a main result. The held-out pool was labelled by two blind judges (kappa 0.92 on "needed?"). The design called for a third pass on their disagreements, but it was not run, so all 26 disagreements on "needed?" or ability count as not needed; Section 7.2 gives the results under each judge alone. As a human check, I labelled a random sample of 100 held-out pairs (40, 30, 30 from final labels 2, 1, 0) without seeing any LLM label: re-weighted to the pool, kappa with the final labels is 0.87 on "needed?" and 0.65 on 0/1/2, the ability matched in 37 of 37 pairs we both called needed, and with my labels on these pairs the main held-out results still hold (+0.14, p = 0.013; +0.19, p = 0.0001).

## 4. How results should be organized
The output is a short ranked list (top 5 or 10) that the agent loads into its context. A good list covers each needed ability at least once rather than repeating one ability: ten Stripe tools for "create an invoice and add a follow-up task" are worse than one Stripe tool and one to-do tool. Ranking within the list matters less than coverage, because the agent reads the whole list. Ideally the retriever would also return an empty list when no tool fits; Section 7.4 tests whether that is possible.

## 5. Evaluation metrics
**Capability recall@k** (main metric, k = 10, also k = 5) is the share of a request's needed abilities that have at least one needed tool in the top k: capR@k(q) = |{c ∈ C_q : some t in the top k has rel(q, t) = 2 and ability(q, t) = c}| / |C_q|. It matches a fixed tool budget and gives no credit for a second tool for an ability already covered, so one server filling the list lowers the score. It is close to COLT's COMP@K but gives partial credit per ability. We also count *complete coverage@10*, the share of requests with capR@10 = 1. Both leave out the 10 no-tool requests, which Section 7.4 treats separately. We also report **recall@10** (share of needed tools found) and **nDCG@10** (gains 2^rel − 1). **Significance:** a two-sided paired randomization test (100,000 sign flips) against BM25 on the same requests, counted only if p < 0.05 / 13 ≈ 0.0038 (Bonferroni over 13 tests). The two held-out comparisons fixed in advance (split and split + whole, each vs hybrid) also pass a 2-comparison correction (0.025).

## 6. Implementation
All systems use the same corpus: MCP-Zero's tool release (Fei et al. 2025; <https://github.com/xfey/MCP-Zero>), 2,797 tools from 308 servers, one record per tool (server name, server summary, tool name, description, parameters). The 13 systems are:

- *Baseline:* BM25 (k1 = 1.2, b = 0.75) over server name, tool name and description, with camelCase and snake_case names split.
- *Tool side:* + Porter stemming; + the server summary appended to every tool (like anchor text); + at most 2 tools per server.
- *Dense and hybrid:* bge-small-en-v1.5 embeddings with and without server text; hybrid = RRF (K = 60) of BM25 and dense, both with server text; hybrid with the per-server cap.
- *Query side:* + a hand-built thesaurus (user words to tool words; an optimistic upper bound, written after seeing failures); + RM3 (settings by 5-fold cross-validation); **split request**: an LLM (Claude Haiku 5.5, fresh context, seeing only the request) writes one short sub-query per needed tool "in the words a tool description would use"; each sub-query is ranked (BM25, or hybrid) and the rankings are fused with RRF; **split + whole**: the same plus the whole request as two more rankings.

Parameters were frozen on development before the held-out run, following a written design (`heldout/DESIGN.md`). Three checks came after the development results: an external run on ToolLens (Qu et al. 2024; <https://github.com/quchangle1/COLT>; 464 API tools, 300 test requests, its own labels; split + whole was designed after it, before the held-out design); after all other results, a *concat control* (the same sub-queries joined into one query, ranked once); and, last, three more external datasets: the ToolBench, UltraTool and ReverseChain subsets of ToolRet (Shi et al. 2025), chosen because most of their requests need several tools, each with its own tool pool (13,862 / 1,171 / 783 tools), with 300 / 300 / all 200 requests sampled at random and only the raw request text used (not the instruction field, which leaks tool wording). Their design and predictions were written before any run (`external/DESIGN_more_datasets.md`) and nothing was tuned afterwards; the sub-queries use the same prompt, written blind in the same way. No external tool collection is copied into our repository (no license is stated), so the judged tools are listed there by id and name and their text is at the links above. The LLM sub-queries are stored, so every run can be reproduced without an LLM.

## 7. Results and analysis
Table 1 gives every system on every metric; Figure 1 shows the main metric with confidence intervals. After the Bonferroni correction, only systems that split the request beat BM25.

**Table 1.** Means over 25 development (Dev) and 40 answerable held-out (HO) requests. \* = better than BM25 at p < 0.0038 (capR@10). Split + whole and concat were not among the development tests.

| System | Dev capR@5 | Dev capR@10 | Dev R@10 | Dev nDCG@10 | HO capR@5 | HO capR@10 | HO R@10 | HO nDCG@10 |
|---|---|---|---|---|---|---|---|---|
| BM25 (baseline) | 0.50 | 0.60 | 0.36 | 0.33 | 0.35 | 0.51 | 0.46 | 0.36 |
| + stemming | 0.50 | 0.60 | 0.35 | 0.31 | 0.35 | 0.52 | 0.44 | 0.34 |
| + server text | 0.48 | 0.62 | 0.35 | 0.32 | 0.43 | 0.50 | 0.46 | 0.38 |
| + server text, max 2/server | 0.42 | 0.56 | 0.31 | 0.31 | 0.35 | 0.42 | 0.36 | 0.35 |
| Dense (bge-small) | 0.46 | 0.54 | 0.33 | 0.36 | 0.36 | 0.47 | 0.44 | 0.38 |
| Dense + server text | 0.50 | 0.60 | 0.40 | 0.38 | 0.47 | 0.62 | 0.59 | 0.49 |
| Hybrid (BM25 + dense, RRF) | 0.56 | 0.62 | 0.38 | 0.39 | 0.44 | 0.56 | 0.53 | 0.46 |
| Hybrid, max 2/server | 0.54 | 0.62 | 0.33 | 0.38 | 0.45 | 0.55 | 0.48 | 0.45 |
| + thesaurus | 0.68 | 0.76 | 0.41 | 0.40 | 0.36 | 0.54 | 0.46 | 0.36 |
| + RM3 | 0.46 | 0.50 | 0.30 | 0.31 | 0.35 | 0.42 | 0.39 | 0.34 |
| Split request (BM25) | 0.80 | 0.90\* | 0.57 | 0.55 | 0.50 | 0.61 | 0.60 | 0.54 |
| Split request (hybrid) | 0.88 | 0.94\* | 0.62 | 0.58 | 0.56 | 0.71\* | 0.67 | 0.57 |
| Split + whole request | 0.74 | 0.84 | 0.57 | 0.54 | 0.55 | 0.75\* | 0.70 | 0.60 |
| Concat control (not one of the 13) | 0.84 | 0.88 | 0.63 | 0.64 | 0.65 | 0.78 | 0.77 | 0.66 |

<img src="results/fig1_systems.png" style="width:92%">

**Figure 1.** Every system on (a) the development set and (b) the held-out set. x-axis: capability recall@10 (mean over requests); each line is a 95% bootstrap confidence interval; the dashed line is BM25. Filled dot = better than BM25 with p < 0.0038 (paired randomization test, Bonferroni for 13 tests); hollow = not significant. Colour = which side of retrieval the system changes.

### 7.1 Adding text to tools moves recall between request types, not up
Server text helps when the request names a product the tool text lacks (Q12 "spend on AWS": the cost tool moves from rank 19 to 2). But every tool of a server shares the same summary, so a matching server lifts *all* its tools (the *sibling flood*): for Q18 (bitcoin price + Discord) all 10 results are Discord tools. This helps single and vague requests but hurts multi-ability ones, so the average stays flat (0.60 → 0.62, p = 1.0; Figure 2). Capping each server at 2 tools fixes two floods but breaks three requests whose needed tool is a server's third-best match. Dense and hybrid retrieval fail on different requests (dense finds Q03's `query` tool, which never says "table", but turns "my drive" into Monday.com documents), and fusing two lists that each miss a different ability does not recover it. Splitting tool names (part of the baseline) adds +0.08 on development and +0.05 on held-out over unsplit names, not significant (p = 0.12, 0.22). Results by request type for every system are in `results/appendix_table.md` in the repository.

<img src="results/fig2_by_type.png" style="width:62%">

**Figure 2.** Capability recall@10 by request type (development set; single n = 10, multi n = 10, vague n = 5). Server text raises single and vague requests but lowers multi-ability ones; splitting raises multi and vague. With 5 vague requests, that group moves in steps of 0.2.

### 7.2 What helps is an LLM rewrite of the request
RM3 hurts (0.60 → 0.50): tool documents are short, so feedback terms are noise. The thesaurus helps (0.76, not significant). Splitting reaches 0.94 on development (11 requests better, 1 worse vs BM25; p = 0.003). Each sub-query names one action in tool words ("send a message to a discord channel"), and for vague requests the LLM adds abilities the request never names (Q23 "trip to Tokyo" becomes lodging and weather), so vague requests go from 0.20 to 1.00.

On the two held-out comparisons fixed in advance, the gain holds at about half the size: split vs hybrid +0.15 (95% CI [+0.05, +0.25]; 14 better, 4 worse; p = 0.006), split + whole vs hybrid +0.19 ([+0.10, +0.28]; p = 0.0001; Figure 3). Against the strongest whole-request system (dense + server text, 0.62; not planned in advance), split + whole still gains +0.13 (p = 0.0007). The conclusions hold under each judge alone and under strict and lenient label sets.

**Table 2.** Held-out requests whose top 10 covers every needed ability (complete coverage@10; descriptive, not planned in advance). *Coverable* = requests for which the pool has a needed tool for every ability.

| Abilities needed | Requests | Hybrid (whole request) | Split + whole | Coverable |
|---|---|---|---|---|
| 1 | 10 | 8 | 10 | 10 |
| 2 | 10 | 3 | 7 | 10 |
| 3 | 10 | 1 | 3 | 7 |
| 4–5 | 10 | 0 | 0 | 3 |
| All | 40 | 12 (30%) | 20 (50%) | 30 |

The largest gain is on two-ability requests (3 → 7). No system fully covers any request with four or five abilities, and only 3 of those 10 could be covered by any ordering of the pooled tools, so part of the gap is the pool, not the retriever.

<img src="results/fig3_heldout.png" style="width:92%">

**Figure 3.** Held-out set. (a) Capability recall@10 by the number of abilities a request needs: splitting helps most for 1–2 abilities; for 3 or more, 10 of the 20 requests include an ability for which no pooled tool was judged needed, which caps every system. (b) Per-request change of split + whole against the whole-request hybrid (x-axis: change; y-axis: number of requests): 14 better, none worse.

**Words or separate rankings?** The concat control joins the same sub-queries into one query and ranks it once: same words, one ranking. It scores 0.88 on development (split 0.94; p = 0.25) and 0.78 on held-out (split 0.71; p = 0.098; +0.22 over hybrid, 19 better, 0 worse). So one ranking of the rewritten text keeps the gain: it comes from what the LLM writes (tool words, synonyms, abilities it infers), not from ranking each part separately, though this control cannot say which of these matters most. Separate rankings add a little on multi-ability development requests, where they stop one server from filling the list.

### 7.3 The rewrite alone does not transfer to external datasets; keeping the whole request does
On ToolLens, with the same prompt and retrievers, splitting hurts: 0.47 → 0.36 (p < 0.0001), and Figure 4 shows that the loss is spread over many requests, not a few outliers. ToolLens requests already contain the tools' parameter vocabulary ("conception date", "IATA code"); the rewrite turns them into generic actions and the needed tools fall from ranks 1–4 to 11–40. The concat control also loses on ToolLens (0.42), so both the rewording and the separate rankings cost recall there.

This is not specific to ToolLens. On the three ToolRet subsets, splitting alone also scores below the whole-request hybrid (table below), though only on ToolBench is the difference significant (−0.05, p = 0.03). Keeping the whole request in the fusion (split + whole, designed after the ToolLens split-only result) scores above the whole request on all three new sets: UltraTool +0.05 (p = 0.0045, still significant at the Bonferroni threshold of 0.0083 for 3 datasets × 2 tests), ReverseChain +0.04 (p = 0.011), ToolBench +0.03 (p = 0.11). On ToolLens it shows no measurable loss (−0.002, p = 0.92), though requests move in both directions and this does not show that the two are equal.

| Metric | MCP dev (25) | MCP held-out (40) | ToolLens (300) | ToolBench (300) | UltraTool (300) | ReverseChain (200) |
|---|---|---|---|---|---|---|
| | capR@10 | capR@10 | R@10 | R@10 | R@10 | R@10 |
| Hybrid (whole request) | 0.62 | 0.56 | 0.47 | 0.52 | 0.64 | 0.44 |
| Split request | **0.94** | 0.71 | 0.36 | 0.47 | 0.63 | 0.40 |
| Split + whole request | 0.84 | **0.75** | **0.46** | **0.55** | **0.69** | **0.48** |

The external sets use tool-level R@10 (each needed tool counts as one ability) with their own labels and tool text, so systems can be compared within a column but values cannot be compared across columns (`results/external_summary.txt`).

**Why? Only half supported.** Within every external set, the more request words occur in the needed tools' text, the more splitting loses: the correlation is negative on all four (Spearman ρ = −0.19 to −0.30, all p < 0.01). When the request already contains the tool's own words, the rewrite drops them. But the same overlap does not explain the difference *between* collections: our MCP development set has higher overlap (0.35) than ToolLens (0.27), yet splitting helps it a lot, and ToolBench has the highest overlap (0.42) but loses less than ToolLens. So the difference between collections has another source, most likely that our requests and ability lists come from the same model family as the splitter (Section 8).

<img src="results/fig4_per_query.png" style="width:78%">

**Figure 4.** Per-request change against the whole-request hybrid (x-axis: change in capability recall@10; y-axis: number of requests). (a, b) Split only. On MCP development 12 requests improve and 1 gets worse; on ToolLens 26 improve and 106 get worse. (c, d) Split + whole. On MCP development 7 better and 0 worse; on ToolLens 39 better and 43 worse, net −0.002: adding the whole request back balances the losses rather than removing them.

### 7.4 Can retrieval scores flag requests no tool can serve?
Every system returns 10 tools for each of the 10 held-out requests that no tool can serve. BM25's raw top-1 score separates them from answerable requests fairly well (AUROC 0.82, 95% CI [0.68, 0.94]; 0.88 [0.78, 0.96] with stemming and server text), but the fused RRF score, which every split system uses, does not do so reliably (hybrid 0.47; split 0.70 [0.46, 0.91]; split + whole 0.59). With only 10 such requests and no tuned threshold, the cost of wrongly rejecting answerable requests is untested. The systems with the best recall are therefore the ones least able to abstain.

### 7.5 Error analysis
A failure is a needed ability with no needed tool in the top 10. 24 (request, ability) pairs fail in at least one of five representative runs:

| Category | n | Example | Fixed by |
|---|---|---|---|
| Vocabulary mismatch | 9 | Q06 "file a bug" vs "create issue" | splitting 9/9, thesaurus 5/9 |
| One server fills the list | 4 | Q18: 10/10 Discord tools | splitting 4/4 |
| One ability fills the list | 3 | Q16: PR tools hide CI tools | splitting 3/3 |
| Ability never named (vague) | 3 | Q23 trip → lodging, weather | splitting 3/3 |
| Dense loses the product name | 3 | Q01 "my drive" → Monday.com | BM25 runs |
| Underspecified tool | 1 | Q03: `query` never says "table" | dense only |
| Unbalanced split | 1 | Q17: email tool at rank 22 | none |

Most failures are on the request side, which is why rewriting the request fixes most of them.

## 8. Limitations and next steps
- **One model family in every role.** Claude models drafted development requests, wrote the held-out requests, judged labels and wrote the sub-queries. The ability list is both the metric's denominator and what the splitter tries to recover, so shared habits may inflate the gain; the absence of any split-only gain on all four external sets is consistent with this. My human check covers only the labels (one labeller, who also wrote the rule).
- **Scale.** 25 + 40 answerable requests; only paired differences of about 0.10–0.17 or more have 80% power, so smaller real effects can easily be missed: "not significant" does not rule out a real effect, and the confidence intervals show the plausible range.
- **Baselines.** One small dense model; no cross-encoder or LLM reranker; no re-implementation of COLT or Re-Invoke.
- **Next steps.** Requests written by people, who also mark which abilities are required (Q23's lodging and weather are one reading of "get ready for my trip"); a splitter from another model family; a comparison with Re-Invoke or COLT and with a single whole-request LLM rewrite; the latency and LLM cost of split + whole; a raw-score "no tool fits" check next to the fused ranking; finding why splitting alone helps on our sets but not on external ones (within-set word overlap explains only part of it).

**For builders:** rewrite the request with an LLM, keep the whole request in the fusion, and add a "no suitable tool" check. **For evaluation:** a gain found on a small self-built collection halved on held-out requests and did not appear on any of four external datasets, so test on both before generalizing.

## 9. Grade contract and contributions
Every required item of the A-level contract is done; only the optional stretch item is not. Each level includes the one above it; the contract is in the progress report (Sample Data and Grade Contract).

| Level | Contract items | Status and where |
|---|---|---|
| B | 25 requests (10 single, 10 multi, 5 vague) with narratives and abilities; pooled 0/1/2 labels with ability tags; BM25 and dense baselines; capR@5, capR@10 and R@10 by request type | Done: §2, §3, §6, Figure 2, `results/appendix_table.md`. The pool is every system's top 10, larger than planned |
| B+ | Tool-side expansion one at a time (split names, stemming, server text); error analysis of at least 20 tagged failures | Done: §7.1, Table 1; 24 failures in §7.5 |
| A- | Thesaurus; RM3 tuned on held-out requests; tool side vs request side by error category | Done: §7.2, §7.5. RM3 is tuned by 5-fold cross-validation (each fold uses the setting chosen on the other four) |
| A | LLM decomposition + RRF, multi-ability results separately; hybrid run; every method on every metric; paired test on capR@10 | Done: §6, §7.2, Figure 2, Table 1, §5. Sub-queries run on BM25 and hybrid, not on the thesaurus (the best A- method, but an optimistic upper bound) |
| Stretch | User-style text for the 514 tools with fewer than 5 description words | Not done |

Beyond the contract: a held-out replication on 50 new requests with its design fixed in advance (§7.2), the concat control (§7.2), the no-tool check (§7.4), four external datasets (§7.3) and 100 blind human labels (§3).

**Who did what.** This is a solo project. I designed the study, wrote the labelling rules, labelled the human samples and ran the experiments, with code written with the help of Claude Code; Claude models drafted requests and labels and wrote the sub-queries (Section 8).

## References
- Chen, Y., et al. 2024. Re-Invoke: Tool Invocation Rewriting for Zero-Shot Tool Retrieval. *Findings of EMNLP 2024*.
- Cormack, G. V., Clarke, C. L. A., Büttcher, S. 2009. Reciprocal Rank Fusion Outperforms Condorcet and Individual Rank Learning Methods. *SIGIR 2009*.
- Fei, X., Zheng, X., Feng, H. 2025. MCP-Zero: Active Tool Discovery for Autonomous LLM Agents. arXiv:2506.01056.
- Qu, C., et al. 2024. Towards Completeness-Oriented Tool Retrieval for Large Language Models. *CIKM 2024*.
- Robertson, S., Zaragoza, H. 2009. The Probabilistic Relevance Framework: BM25 and Beyond. *Foundations and Trends in IR* 3(4).
- Shi, Z., et al. 2025. Retrieval Models Aren't Tool-Savvy: Benchmarking Tool Retrieval for Large Language Models. *ACL 2025*. arXiv:2503.01763.
- Xiao, S., et al. 2023. C-Pack: Packaged Resources To Advance General Chinese Embedding. arXiv:2309.07597.

## Part 2: Sample requests, narratives and judged tools
Six requests (development: single, multi, vague; held-out: 0, 2 and 5 abilities). For each: the needed abilities, the narrative, one needed tool per ability, one partial tool, and the two highest-ranked BM25 tools judged not relevant. Tool text is shortened. All 75 requests in the same format, with every judged tool in the label files: `results/appendix_examples.md` in the repository (<https://github.com/hans2001/tool-retrieval-cs6200/blob/main/results/appendix_examples.md>).

### Development requests (3 of 25)

**Q01** (single) find the Q3 planning doc I saved in my drive last week  
*Abilities:* C1 search files in cloud storage  
*Narrative:* The user wants the agent to find a "Q3 planning doc" saved last week. “My drive” most likely means Google Drive (“My Drive” is its root folder). Relevant: tools that search or list files in Google Drive, ideally by name or modified date. Not relevant: tools for other storage (local disk, other doc apps), and tools that run commands or write/delete data.  
*Needed (2):* Google Drive: `search` ("Search for files in Google Drive") [C1]  
*Partial (1):* Google Sheets: `list_spreadsheets` ("Lists spreadsheets in the configured Drive folder (Service Account)…") [C1]  
*Not relevant (0), ranked high by BM25:* AWS Athena: `list_saved_queries` ("List all saved (named) queries in Athena"); Google Calendar: `find_free_time` ("Find available time slots in the calendar")

**Q07** (multi) pull last month's sales numbers from our database and put them in a spreadsheet  
*Abilities:* C1 run SQL query; C2 write spreadsheet rows  
*Narrative:* The user wants last month's sales data copied from a company database into a spreadsheet, so the agent needs both a tool that runs a read query on a SQL database and a tool that writes rows into a spreadsheet. Tools that only create or share a spreadsheet help with setup but don't move the data. Tools for unrelated "monthly" data are not relevant.  
*Needed (2):* ClickHouse: `run_select_query` ("Execute SQL queries on your ClickHouse cluster.") [C1]; Google Sheets: `add_rows` ("Appends rows to the end of a sheet (after the last row with data).") [C2]  
*Partial (1):* Couchbase: `run_sqlpp_query` ("Run a SQL++ query on a specified scope. The `READ_ONLY_QUERY_MODE`…") [C1]  
*Not relevant (0), ranked high by BM25:* Chess.com: `get_player_games_by_month` ("Get a player's games for a specific month from Chess.com"); Okta: `get_user_last_location` ("Retrieves the last known location and login information for a user…")

**Q23** (vague) help me get ready for my trip to Tokyo  
*Abilities:* C1 find a place to stay or plan the trip, C2 check the weather at the destination.  
*Narrative:* Underspecified trip help. Relevant: tools that search lodging or travel plans/places (C1) and tools that return a weather forecast for a city and dates (C2). Travel tools tied to another country (Dutch trains) and generic web search are partial at most.  
*Needed (2):* Airbnb: `airbnb_search` ("Search for Airbnb listings") [C1]; mcp_weather: `get_weather_by_datetime_range` ("Retrieves weather information for a specified city between start and…") [C2]  
*Partial (1):* AWS: `Get Details for Specific Places` ("Get details for specific places by PlaceId.") [C1]  
*Not relevant (0), ranked high by BM25:* Telegram: `get_me` ("Get your user info."); Logfire: `get_logfire_records_schema` ("Get the OpenTelemetry schema to help with custom queries")

### Held-out requests (3 of 50)

**H01** (0 abilities) Post a tweet on X announcing our v2.0 release and include the changelog link.  
*Abilities:* none (NO-TOOL CHECK)  
*Narrative:* Needs posting to X/Twitter; no listed server publishes to X. Slack, Discord, Telegram and web scrapers are not relevant, so nothing in the catalogue fits.  
*Needed (2):* none (no tool in the catalogue can serve it)  
*Partial (1):* Graphlit: `Twitter/X` ("Sends notifications to Twitter/X.")  
*Not relevant (0), ranked high by BM25:* DevHub: `create_blog_post` ("Creates a new blog post. The content should be in HTML format and…"); Graphlit: `Twitter/X` ("Connects to Twitter/X to ingest tweets and media.")  
*Note after judging:* the narrative was written before judging and missed one tool. Graphlit has two tools named `Twitter/X`: one only reads tweets (0); the other is a third-party connector that "sends notifications to Twitter/X" but does not say it can post a tweet with a link. The two judges gave it 1 and 2, and my blind label was 1, so it counts as partial and H01 stays a no-tool request.

**H29** (2 abilities) Help me find the quickest way from Amsterdam Centraal to Utrecht tomorrow and tell me whether it will rain.  
*Abilities:* C1 plan train journey; C2 check weather  
*Narrative:* The user is travelling by train in the Netherlands tomorrow and wants the fastest connection from Amsterdam Centraal to Utrecht, plus whether to expect rain. Relevant: a tool that plans a rail journey with times and transfers (C1) and a tool that gives the weather for a city on a given day (C2). Partial: general route or directions tools (Google Maps, AWS, Travel Planner), which do not plan trains, and current-weather tools, which cannot say anything about tomorrow. Not relevant: tools that only look up the user's own account or unrelated services.  
*Needed (2):* NS Travel Information: `Journey Planning` ("Finds optimal travel routes with transfers and real-time updates.") [C1]; mcp_weather: `get_weather_by_datetime_range` ("Retrieves weather information for a specified city between start and…") [C2]  
*Partial (1):* AWS: `Calculate Routes Between Locations` ("Calculate routes between locations with turn-by-turn directions.")  
*Not relevant (0), ranked high by BM25:* Bitrise: `me` ("Get info from the currently authenticated user account"); Telegram: `get_me` ("Get your user info.")

**H46** (5 abilities) Something's wrong in production: find the errors, check the numbers, see what changed recently in the code, open a ticket, and warn the team.  
*Abilities:* C1 find recent errors; C2 check metrics; C3 check recent code changes; C4 open ticket; C5 alert team chat  
*Narrative:* An on-call engineer wants the agent to triage a production incident end to end: pull recent errors or error logs (C1), check service metrics (C2), list recent code changes (C3), open a ticket or incident (C4) and post an alert in the team chat (C5). The request names no product, so any tool that can do one of these counts as needed (e.g. Sentry or Grafana logs; Prometheus, Datadog or Logfire; Git or GitHub; Jira or ServiceNow; Slack or Discord). Partial: tools that look at a nearby signal but not the one asked for (slow traces instead of errors). Not relevant: tools that manage infrastructure (list pods, install packages), plan tasks or read unrelated databases.  
*Needed (2):* Dynatrace: `send_slack_message` ("Sends Slack messages using the Slack Connector.") [C5]; Grafana: `query_loki_logs` ("Query and retrieve logs using LogQL (either log or metric queries)") [C1]; Logfire: `arbitrary_query` ("Run custom SQL queries on your OpenTelemetry traces and metrics") [C2]; Git: `git_log` ("Shows the commit logs") [C3]; ServiceNow: `create_incident` ("Create a new incident in ServiceNow") [C4]  
*Partial (1):* Grafana: `find_slow_requests` ("Finds slow requests from the relevant tempo datasources")  
*Not relevant (0), ranked high by BM25:* code-executor: `check_installed_packages` ("Checks if packages are already installed in the environment."); Kubernetes and OpenShift: `pods_list_in_namespace` ("List all the Kubernetes pods in the specified namespace in the…")  
*Note after judging:* the first narrative listed example products only; it was revised after judging to state the product-neutral rule of Section 3 that the labels follow.
