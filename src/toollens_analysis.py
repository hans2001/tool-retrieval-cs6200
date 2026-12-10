"""Why does splitting hurt on ToolLens? Saved, re-runnable versions of the Section 4.5 statistics (reviewer W10).

Definitions (same for both collections):
  request words   = set of Porter-stemmed tokens of the request, minus a small stopword list
  overlap(q)      = share of request words that occur in the indexed text of at least one needed tool
                    (MCP: tool record text = server + tool name + description; ToolLens: the corpus text field)
  name match      = a needed tool shares at least one word of its tool/API name with the request
  tool text words = whitespace words of the indexed text (and of the description alone)
  split gain      = per-request (capability) recall@10 of split (hybrid) minus hybrid
MCP needed tools = label 2 in data/qrels_draft.tsv; ToolLens needed tools = its test qrels.

Usage: python src/toollens_analysis.py   -> prints, writes results/toollens_analysis.txt
"""
import csv
import re

import numpy as np
from scipy.stats import spearmanr

from bm25 import load_corpus
from evaluate import load_qrels, load_queries, load_run, per_query
from run_bm25 import stem_tokens
from toollens import ROOT, load

STOP = set(stem_tokens("a an the of to for in on at by with and or from into my our me i we you your it this that "
                       "is are be can could please would like need want get give find use using about all any some "
                       "which what how do does its their them then also as so if"))


def words(text):
    return {t for t in stem_tokens(text) if t not in STOP}


def overlap(qtext, tool_texts):
    q = words(qtext)
    tw = set().union(*(words(t) for t in tool_texts)) if tool_texts else set()
    return len(q & tw) / len(q) if q else 0.0


def main():
    out = []
    # ---------------- ToolLens ----------------
    corpus, qrels, sample, subs = load()
    text_of = {c["_id"]: c["text"] for c in corpus}
    field = lambda t, k: (re.search(rf"{k}:(.*?)(?:, [a-z_]+:|$)", text_of[t]) or [None, ""])[1]
    per = {r["sid"]: r for r in csv.DictReader(open(ROOT / "results" / "toollens_perquery.tsv", encoding="utf-8"), delimiter="\t")}
    ov, gain, name_hits, n_tools = [], [], 0, 0
    for sid, oqid, text in sample:
        need = sorted(qrels[oqid])
        ov.append(overlap(text, [text_of[t] for t in need]))
        gain.append(float(per[sid]["decomp_hybrid:R@10"]) - float(per[sid]["hybrid:R@10"]))
        q = words(text)
        for t in need:
            n_tools += 1
            name_hits += bool(q & words(field(t, "tool_name") + " " + field(t, "api_name")))
    ov, gain = np.array(ov), np.array(gain)
    rho = spearmanr(ov, gain)
    cuts = np.quantile(ov, [1 / 3, 2 / 3])
    terc = [gain[ov <= cuts[0]].mean(), gain[(ov > cuts[0]) & (ov <= cuts[1])].mean(), gain[ov > cuts[1]].mean()]
    enough = np.array([len(subs[sid]) >= len(qrels[oqid]) for sid, oqid, _ in sample])
    need_n = np.array([len(qrels[oqid]) for _, oqid, _ in sample])
    out_split = (f"  under-splitting: {len(subs) and np.mean([len(subs[s]) for s, _, _ in sample]):.2f} sub-queries vs "
                 f"{need_n.mean():.2f} needed tools per request; split gain when #sub-queries >= #needed tools "
                 f"{gain[enough].mean():+.3f} (n = {enough.sum()}), when fewer {gain[~enough].mean():+.3f} (n = {(~enough).sum()})")
    tl_len = [len(text_of[t].split()) for t in text_of]
    tl_desc = [len(field(t, "api_description").split()) for t in text_of]
    out += [f"ToolLens (300 sampled requests, {len(text_of)} tools)",
            f"  mean overlap {ov.mean():.3f}; split gain vs overlap: Spearman rho {rho.statistic:+.3f} (p = {rho.pvalue:.4f})",
            f"  split gain by overlap tercile (low, mid, high): {terc[0]:+.3f} {terc[1]:+.3f} {terc[2]:+.3f}",
            f"  needed tools sharing a tool/API-name word with the request: {name_hits}/{n_tools} = {name_hits / n_tools:.1%}",
            f"  tool text words: indexed text median {np.median(tl_len):.0f}, description only median {np.median(tl_desc):.0f}",
            out_split]
    # ---------------- MCP development set ----------------
    mcp = {d["id"]: d for d in load_corpus()}
    queries, qr = load_queries(), load_qrels(ROOT / "data" / "qrels_draft.tsv")
    sc = {r: per_query(load_run(ROOT / "runs" / f"{r}.tsv"), queries, qr) for r in ["hybrid", "decomp_hybrid_blind"]}
    mov, mgain, mhits, mn = [], [], 0, 0
    for q in queries:
        need = [t for t, (rel, _) in qr[q].items() if rel == 2]
        mov.append(overlap(queries[q]["text"], [mcp[t]["text"] for t in need]))
        mgain.append(sc["decomp_hybrid_blind"][q]["capR@10"] - sc["hybrid"][q]["capR@10"])
        for t in need:
            mn += 1
            mhits += bool(words(queries[q]["text"]) & words(mcp[t]["tool"]))
    mov, mgain = np.array(mov), np.array(mgain)
    med = np.median(mov)
    out += [f"MCP development set (25 requests, {len(mcp)} tools)",
            f"  mean overlap {mov.mean():.3f}; split gain: low-overlap half {mgain[mov <= med].mean():+.3f} "
            f"(n = {(mov <= med).sum()}), high-overlap half {mgain[mov > med].mean():+.3f} (n = {(mov > med).sum()})",
            f"  needed tools sharing a tool-name word with the request: {mhits}/{mn} = {mhits / mn:.1%}",
            f"  tool text words: indexed text median {np.median([len(d['text'].split()) for d in mcp.values()]):.0f}, "
            f"description only median {np.median([len(d['description'].split()) for d in mcp.values()]):.0f}"]
    text = "\n".join(out)
    print(text)
    (ROOT / "results" / "toollens_analysis.txt").write_text(text + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
