"""Pool candidates that still need labels.

Pool for a query = union of the top DEPTH tools of every run in runs/ + up to PER_CAP keyword
matches per needed ability (catches tools no run finds; a match is a CANDIDATE, not a label).
Tools already in the given qrels file are skipped.

Usage: python src/pool.py [--no-extra] data/qrels_draft.tsv Q11 Q12 ...  (--no-extra: run top-10s only, for re-pooling after new runs)  -> prints TSV: qid, source, tool_id, server, tool, description
"""
import pathlib
import re
import sys

from bm25 import load_corpus
from evaluate import load_qrels

ROOT = pathlib.Path(__file__).resolve().parent.parent
DEPTH, PER_CAP = 10, 8

# keyword patterns per ability; "srv:" = match on the server name/summary too
EXTRA = {
    "Q11": {"C1": r"translat"},
    "Q12": {"C1": r"\bcosts?\b|billing|spend"},
    "Q13": {"C1": r"directions?|calculat\w*[ _]?route|journey"},
    "Q14": {"C1": r"\bpods?\b|kubernetes.*(events|resources)"},
    "Q15": {"C1": r"pdf"},
    "Q16": {"C1": r"(workflow[ _]?runs?|build[ _]?(log|status)|get[ _]?builds?|pipeline|job[ _]?logs?)",
            "C2": r"(create|open)\w*[ _]?(pull[ _]?request|merge[ _]?request)"},
    "Q17": {"C1": r"free[ _]?(time|slot)|availab\w*.*(slot|time)", "C2": r"send\w*[ _]?e?-?mail|(draft|send)_email"},
    "Q18": {"C1": r"(crypto|bitcoin|btc|coin)\w*.*price|price\w*.*(crypto|coin|token)|quotes?[ _]?latest",
            "C2": r"srv:discord.*(send|post)"},
    "Q19": {"C1": r"(fetch|scrape|read)\w*.*(url|web ?page|page)|webpage[ _-]?to", "C2": r"(create|edit|write|append)\w*[ _-]?note"},
    "Q20": {"C1": r"create\w*[ _-]?invoice", "C2": r"(create|add)\w*[ _-]?task"},
    "Q21": {"C1": r"srv:sentry|(get|list)\w*[ _]?(errors?|crash)", "C2": r"create\w*[ _]?(issue|ticket)"},
    "Q22": {"C1": r"srv:^(datadog|dynatrace|grafana|raygun|logfire|prometheus|axiom|sentry)|slow|latency|apm|traces?"},
    "Q23": {"C1": r"airbnb|lodging|hotel|travel|places?[ _]?search|search[ _]?places", "C2": r"weather|forecast"},
    "Q24": {"C1": r"profit|trial[ _-]?balance|retrieve_?balance|load_transactions|bank[ _-]?transactions|cash[ _-]?flow|expenses?"},
    "Q25": {"C1": r"generat\w*[ _-]?(an? )?images?|images?[ _-]?generat|text[ _-]to[ _-]image|flux|(search|find)\w*.*(images?|photos?|artworks?)"},
}


def run_files():
    return sorted((ROOT / "runs").glob("*.tsv"))


def main(qrels_path, qids):
    corpus = load_corpus()
    by_id = {d["id"]: d for d in corpus}
    judged = load_qrels(qrels_path)
    from run_bm25 import srv_text, stem_tokens
    from bm25 import BM25
    from evaluate import load_queries
    bm = BM25([srv_text(d) for d in corpus], tokenizer=stem_tokens)
    queries = load_queries()
    score = {q: dict(zip((d["id"] for d in corpus), bm.scores(queries[q]["text"]))) for q in qids}
    for qid in qids:
        seen, rows = set(judged.get(qid, {})), []
        for rf in run_files():
            for line in rf.open(encoding="utf-8"):
                q, r, t, _ = line.split("\t")
                if q == qid and int(r) <= DEPTH and t not in seen:
                    seen.add(t)
                    rows.append((f"{rf.stem}#{r}", t))
        for cap, pat in EXTRA.get(qid, {}).items():
            srv = pat.startswith("srv:")
            pat = pat[4:] if srv else pat
            text = (lambda d: f"{d['server']} {d['server_summary']} {d['tool']} {d['description']}") if srv \
                else (lambda d: f"{d['tool']} {d['description']}")
            hits = [d["id"] for d in corpus if d["id"] not in seen and re.search(pat, text(d), re.I)]
            hits.sort(key=lambda t: -score[qid][t])  # most query-like first
            for t in hits[:PER_CAP]:
                seen.add(t)
                rows.append((f"extra {cap}", t))
        for src, t in rows:
            d = by_id[t]
            desc = d["description"].replace("\t", " ").replace("\n", " ")[:140]
            print(f"{qid}\t{src}\t{t}\t{d['server']}\t{d['tool']}\t{desc}")


if __name__ == "__main__":
    args = sys.argv[1:]
    if args[0] == "--no-extra":
        EXTRA.clear()
        args = args[1:]
    main(args[0], args[1:])
