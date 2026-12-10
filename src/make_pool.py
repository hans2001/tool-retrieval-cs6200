"""Build a judging sheet: top-k BM25 candidates per draft query, with empty label columns.

Usage: python src/make_pool.py [k]   -> writes data/judging_sheet.md
Labels to fill in by hand: rel = 0 / 1 / 2, cap = which needed capability the tool covers (e.g. C1).
"""
import pathlib
import sys

from bm25 import BM25, load_corpus

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "judging_sheet.md"

# DRAFT queries: type = single / multi / vague; caps = capabilities the agent needs
QUERIES = [
    ("Q01", "single", "find the Q3 planning doc I saved in my drive last week", ["C1 search files in cloud storage"]),
    ("Q02", "single", "what will the weather be in Boston tomorrow", ["C1 weather forecast"]),
    ("Q03", "single", "show me which tables exist in our postgres database", ["C1 list database tables"]),
    ("Q04", "single", "search the web for recent news about MCP security problems", ["C1 web search"]),
    ("Q05", "single", "find recent research papers about dense retrieval", ["C1 search academic papers"]),
    ("Q06", "multi", "file a bug for this crash and notify the team on slack", ["C1 create issue/ticket", "C2 send chat message"]),
    ("Q07", "multi", "pull last month's sales numbers from our database and put them in a spreadsheet", ["C1 run SQL query", "C2 write spreadsheet rows"]),
    ("Q08", "multi", "read the latest emails from my manager and add any meetings to my calendar", ["C1 read email", "C2 create calendar event"]),
    ("Q09", "multi", "take a screenshot of our homepage and post it in the team chat", ["C1 browser screenshot", "C2 send chat message (with file)"]),
    ("Q10", "vague", "help me remember what we decided about pricing", ["C1 search notes / knowledge base / memory"]),
]


# Extra pool: keyword patterns per capability, to catch tools BM25 misses
# (pooling only - a match is a CANDIDATE, not a relevance label)
EXTRA = {
    "Q01": {"C1": r"(search|find|list|get)\w*.*\b(files?|documents?|docs?|drive)\b"},
    "Q02": {"C1": r"weather|forecast"},
    "Q03": {"C1": r"(list|show|get|describe)\w*[ _]?(tables|schema)|postgres",
            # Postgres tools whose own text never says "tables" (e.g. PostgreSQL `query`):
            # match on server name / summary too. "srv:" = also search server fields.
            "C1 (postgres server)": r"srv:(postgres|\bneon\b).*\b(sql|query|tables?|schema)\b"},
    "Q04": {"C1": r"(web|news)[ _-]?search|search\w*.*\b(web|news|internet)\b"},
    "Q05": {"C1": r"papers?|arxiv|scholar|academic|publications?"},
    "Q06": {"C1": r"create\w*[ _]?(issue|ticket|bug)", "C2": r"(send|post)\w*.*\b(message|msg|slack)"},
    "Q07": {"C1": r"(execute|run|read)\w*[ _]?(sql|query)|\bsql\b",
            "C2": r"(append|write|update|add|insert)\w*.*\b(rows?|sheets?|spreadsheets?|cells?|values)\b"},
    "Q08": {"C1": r"(read|get|search|list|fetch)\w*.*\b(e-?mails?|gmail|inbox)\b",
            "C2": r"(create|add|schedule|insert)\w*[ _]?(event|meeting|appointment)"},
    "Q09": {"C1": r"screenshot", "C2": r"(send|post)\w*.*\b(message|msg)\b"},
    "Q10": {"C1": r"memory|memories|knowledge|\bnotes?\b|remember|recall"},
}
PER_CAP = 8


def main():
    import re
    k = int(sys.argv[1]) if len(sys.argv) > 1 else 10
    corpus = load_corpus()
    bm25 = BM25([d["text"] for d in corpus])
    out = ["# Judging sheet (pool = BM25 top-%d + keyword extras, DRAFT queries)\n" % k,
           "rel: 0 not useful, 1 related / partial substitute, 2 needed. cap: which capability it covers.\n"]
    row = lambda tag, d: (f"| {tag} | {d['id']} | {d['server']} | {d['tool']} | "
                          f"{d['description'].replace('|', '/').replace(chr(10), ' ')[:90]} |  |  |")
    for qid, qtype, q, caps in QUERIES:
        top, s = bm25.search(q, k)
        out.append(f"\n## {qid} ({qtype}): {q}\n")
        out.append("Capabilities: " + "; ".join(caps) + "\n")
        out.append("Narrative: TODO (write: what the user wants, what counts as relevant / not relevant)\n")
        out.append("| from | id | server | tool | description | rel | cap |\n|---|---|---|---|---|---|---|")
        seen = set(top)
        for r, i in enumerate(top, 1):
            out.append(row(f"BM25 #{r}", corpus[i]))
        for cap, pat in EXTRA.get(qid, {}).items():
            srv = pat.startswith("srv:")
            pat = pat[4:] if srv else pat
            text = (lambda d: f"{d['server']} {d['server_summary']} {d['tool']} {d['description']}") if srv \
                else (lambda d: f"{d['tool']} {d['description']}")
            hits = [i for i, d in enumerate(corpus) if i not in seen and re.search(pat, text(d), re.I)]
            hits.sort(key=lambda i: s[i], reverse=True)  # most query-like first
            for i in hits[:PER_CAP]:
                seen.add(i)
                out.append(row(f"extra {cap}", corpus[i]))
    OUT.write_text("\n".join(out) + "\n", encoding="utf-8")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
