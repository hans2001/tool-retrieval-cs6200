# Error analysis (2026-12-08, draft labels)

A failure = a needed ability (query, C*) with no label-2 tool in the top 10 of a run.
Columns = rank of the best label-2 tool for that ability in each run (">100" = not in the top 100).
24 (query, ability) pairs fail in at least one of the five runs below; 20 fail in bm25_base or bm25_stem_srv.

| # | qid / ability | base | +srv | dense_srv | +thes | decomp (blind, hybrid) | cause | category |
|---|---|---|---|---|---|---|---|---|
| 1 | Q03 C1 postgres tables | 82 | 16 | **7** | 16 | 17 | the only needed tool, PostgreSQL `query`, never says "table"; "postgres" ≠ "PostgreSQL" token | underspecified tool |
| 2 | Q06 C1 file a bug | >100 | 23 | 16 | 26 | **4** | "file a bug" vs tools' "create issue"; "file" matches file tools | vocabulary mismatch |
| 3 | Q07 C1 pull sales numbers | 41 | 75 | **7** | 12 | **4** | "pull ... numbers" vs "run SQL query"; "month" matches Chess.com | vocabulary mismatch |
| 4 | Q07 C2 put in a spreadsheet | >100 | 71 | 57 | **2** | **7** | "put them in" vs "add rows" | vocabulary mismatch |
| 5 | Q08 C2 add meetings to calendar | 40 | **9** | **10** | 12 | **2** | "add meetings" vs "create event" | vocabulary mismatch |
| 6 | Q09 C2 post in team chat | 32 | 31 | 20 | **5** | **2** | no product named; "chat" vs "send message to channel" | vocabulary mismatch |
| 7 | Q10 C1 remember pricing decision | >100 | **4** | 99 | **7** | **3** | "remember" only in the Memory server's summary | vocabulary mismatch |
| 8 | Q12 C1 spend on AWS | 19 | **2** | **2** | **4** | **1** | "spend" vs "cost" | vocabulary mismatch |
| 9 | Q19 C2 obsidian notes | 59 | **5** | **2** | **4** | **1** | "save content" matches Membase `save_message` | vocabulary mismatch |
| 10 | Q25 C1 picture for blog | >100 | >100 | 28 | >100 | **4** | "picture" vs "image"; "blog" pulls blog-post tools | vocabulary mismatch + topic word |
| 11 | Q16 C2 open a PR | **10** | 22 | **3** | 18 | **4** | 6 Gitee tools fill the list (server text) | sibling flood |
| 12 | Q18 C1 bitcoin price | **6** | 28 | **1** | **4** | **1** | 10/10 Discord tools (server text) | sibling flood |
| 13 | Q18 C2 post to discord | **1** | **6** | >100 | **1** | **2** | dense: price tools of 6 crypto servers fill the list | one ability fills the list |
| 14 | Q19 C1 fetch web page | **9** | 13 | 15 | **7** | **2** | obsidian-mcp tools fill the list (7–10 of 10) | sibling flood |
| 15 | Q20 C2 todo task | **7** | 26 | 37 | **10** | **2** | 10/10 Stripe tools | sibling flood |
| 16 | Q08 C1 read emails from manager | 44 | 26 | 67 | >100 | **6** | generic words ("read", "my") match Figma, etc.; thesaurus "mail message" pulls chat tools | one ability fills the list |
| 17 | Q16 C1 CI build failed | 16 | 14 | **1** | **1** | **2** | PR tools (GitHub reviews) fill the list | one ability fills the list |
| 18 | Q23 C1 lodging for Tokyo trip | >100 | >100 | 30 | 29 | **4** | request names no ability; needs world knowledge (trip → stay, weather) | implicit ability (vague) |
| 19 | Q23 C2 weather for trip | >100 | >100 | **10** | >100 | **1** | same | implicit ability (vague) |
| 20 | Q24 C1 our finances | >100 | >100 | 80 | **1** | **2** | "finances" vs "profit and loss / balance sheet" | implicit ability (vague) |
| 21 | Q01 C1 my drive | **2** | **9** | >100 | **2** | **1** | dense loses the product word "drive" → generic doc tools (Monday.com) | dense drops the product name |
| 22 | Q04 C1 web news on MCP security | **2** | **1** | 11 | **1** | **1** | dense follows the topic ("security") → threat-intel tools | dense: topic beats action |
| 23 | Q09 C1 screenshot | **1** | **1** | 16 | **1** | **4** | dense: chat tools outrank the screenshot tool | dense: topic beats action |
| 24 | Q17 C2 email the client | **9** | 38 | 32 | 14 | 22 | decomposer made 2 of 3 sub-queries about the calendar → RRF fills the list with calendar tools | unbalanced decomposition |

Bold = success (rank ≤ 10).

## Counts by category (24 pairs)
- vocabulary mismatch (user words ≠ tool words): 9 (#2–#10)
- sibling flood (one server fills the list): 4 (#11, #12, #14, #15)
- one ability fills the list (several servers, same ability): 3 (#13, #16, #17)
- implicit ability in a vague request: 3 (#18–#20)
- dense drops the product name / follows the topic: 3 (#21–#23)
- underspecified tool: 1 (#1)
- unbalanced decomposition: 1 (#24)

## What fixes what
- Vocabulary mismatch: decomposition fixes 9/9, the thesaurus 5/9, server text 4/9, dense_srv 4/9.
- Sibling flood and "one ability fills the list": decomposition fixes 7/7 (each ability gets its own ranking before fusion); the per-server cap fixes only the same-server case.
- Implicit abilities: only decomposition (3/3) and the thesaurus for Q24; nothing document-side helps.
- Still failing with decomposition: #1 (tool text never says "table") and #24 (the decomposer's own split).
