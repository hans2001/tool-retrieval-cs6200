"""Concat control (added 2026-12-09, after all main results): is the gain of splitting from the LLM's WORDS
or from the separate rankings?

  concat_hybrid   join the blind LLM sub-queries into ONE query string and run it once through the same
                  retrievers as split (bm25_stem_srv + dense_srv, RRF). Same words as split, one ranking.

  concat ~ split   -> the gain comes from the LLM's rewritten words
  concat ~ hybrid  -> the gain comes from one ranking per ability
It does NOT separate "the LLM adds abilities the request never names" (the concat query has those words too),
and it is not a natural LLM rewrite. No LLM calls; the decompositions are the existing blind files.

On the MCP sets the pool was built from the 13 systems only, so tools that only concat retrieves are
unlabelled and count as not needed: concat is a LOWER bound; judged@10 is reported.

Usage (from ir-project/):  python src/concat_control.py   -> prints, writes results/concat_control.txt
"""
import collections
import importlib
import json
import pathlib
import subprocess
import sys

import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent


def boot_ci(d, seed=0):
    rng = np.random.default_rng(seed)
    return np.percentile(d[rng.integers(0, len(d), (20000, len(d)))].mean(1), [2.5, 97.5])


def compare(out, sc, pairs, perm_test):
    for a, b in pairs:
        d = sc[a] - sc[b]
        lo, hi = boot_ci(d)
        out.append(f"  {a:14s} vs {b:14s} {d.mean():+.3f} [{lo:+.3f}, {hi:+.3f}]  better/worse {(d > 0).sum()}/{(d < 0).sum()}"
                   f"  p={perm_test(sc[a], sc[b]):.4f}")


def build_concat(src_root, decomp_name):
    """Run inside one collection's src/ (dev = ir-project, held-out = ir-project/heldout); returns {qid: ranking}."""
    sys.path.insert(0, str(src_root / "src"))
    for m in ["bm25", "fusion", "run_bm25", "run_dense", "evaluate", "run_decomp", "significance"]:
        sys.modules.pop(m, None)
    bm25 = importlib.import_module("bm25"); fusion = importlib.import_module("fusion")
    run_bm25 = importlib.import_module("run_bm25"); run_dense = importlib.import_module("run_dense")
    run_decomp = importlib.import_module("run_decomp")
    corpus, subs = bm25.load_corpus(), run_decomp.load_decomp(decomp_name)
    ids = np.array([d["id"] for d in corpus])
    bm = bm25.BM25([run_bm25.srv_text(d) for d in corpus], tokenizer=run_bm25.stem_tokens)
    dvec = np.load(src_root / "data" / "emb_dense_srv.npy")
    enc = run_dense.Encoder()
    runs = {}
    for qid, sq in subs.items():
        text = " ".join(sq)
        b = list(ids[np.argsort(-np.array(bm.scores(text)))[:100]])
        d = list(ids[np.argsort(-(dvec @ enc.encode([run_dense.QUERY_PREFIX + text])[0]))[:100]])
        runs[qid] = fusion.rrf([b, d])
    fusion.write("concat_hybrid_blind", runs)
    sys.path.pop(0)
    return runs


def dev(out):
    build_concat(ROOT, "decomp_blind.tsv")
    sys.path.insert(0, str(ROOT / "src"))
    from evaluate import load_qrels, load_queries, load_run, per_query
    from significance import perm_test
    queries, qrels = load_queries(), load_qrels(ROOT / "data" / "qrels_draft.tsv")  # full dev label set used for every dev result (qrels.tsv = round 1 only)
    extra = ROOT / "data" / "concat_labels_opus.tsv"   # tools only concat retrieves, labelled blind by the draft judge's model
    if extra.exists():
        for q, t in load_qrels(extra).items():
            for tid, v in t.items():
                qrels[q].setdefault(tid, v)
    qids = list(queries)
    names = {"bm25": "bm25_base", "hybrid": "hybrid", "split": "decomp_hybrid_blind",
             "split+whole": "decomp_whole_blind", "concat": "concat_hybrid_blind"}
    rows = {k: per_query(load_run(ROOT / "runs" / f"{v}.tsv"), queries, qrels) for k, v in names.items()}
    sc = {k: np.array([rows[k][q]["capR@10"] for q in qids]) for k in names}
    out.append(f"=== MCP development ({len(qids)} requests), capability recall@10, final labels ===")
    for k in names:
        jd = np.mean([rows[k][q]["judged@10"] for q in qids])
        by = {t: np.mean([rows[k][q]["capR@10"] for q in qids if queries[q]["type"] == t]) for t in ["single", "multi", "vague"]}
        out.append(f"  {k:12s} {sc[k].mean():.3f}   single {by['single']:.3f} multi {by['multi']:.3f} vague {by['vague']:.3f}"
                   f"   judged@10 {jd:.3f}")
    compare(out, sc, [("concat", "hybrid"), ("concat", "split"), ("split", "hybrid")], perm_test)
    sys.path.pop(0)


def heldout(out):
    H = ROOT / "heldout"
    build_concat(H, "decomp_blind.tsv")
    sys.path.insert(0, str(H / "src"))
    for m in ["significance", "analyze_heldout", "agreement", "evaluate"]:
        sys.modules.pop(m, None)
    import analyze_heldout as ah
    from significance import perm_test
    import csv
    raw = {r["hid"]: r for r in csv.DictReader((H / "data" / "queries_raw.tsv").open(encoding="utf-8"), delimiter="\t")}
    A, B = ah.read_labels("labelsA"), ah.read_labels("labelsB")
    for L, f in [(A, "concatA.tsv"), (B, "concatB.tsv")]:   # tools only concat retrieves, same judge models, blind
        p = H / "data" / f
        if p.exists():
            for line in p.open(encoding="utf-8"):
                x = [s.strip() for s in line.rstrip("\n").split("\t")]
                if len(x) >= 3 and x[2] in {"0", "1", "2"}:
                    L.setdefault((x[0], x[1]), (int(x[2]), x[3] if len(x) > 3 and x[2] != "0" else "-"))
    keys = set(A) | set(B)

    def final(k):  # same rule as analyze_heldout.py (no adjudication file exists)
        a, b = A.get(k, (0, "-")), B.get(k, (0, "-"))
        if (a[0] == 2) == (b[0] == 2) and (a[0] != 2 or a[1] == b[1]):
            return (2, a[1]) if a[0] == 2 else (min(a[0], b[0]), "-")
        return (min(a[0], 1), "-")
    L = {k: final(k) for k in keys}
    caps = {}
    for q in sorted(raw):
        n = int(raw[q]["n_abilities"])
        if n == 0:
            found = sorted({c for (qq, t), (r, c) in L.items() if qq == q and r == 2})
            if found:
                caps[q] = found
        else:
            caps[q] = [f"C{i}" for i in range(1, n + 1)]
    ans = sorted(caps)
    names = {"bm25": "bm25_base", "hybrid": "hybrid", "dense_srv": "dense_srv", "split": "decomp_hybrid_blind",
             "split+whole": "decomp_whole_blind", "concat": "concat_hybrid_blind"}
    runs = {k: ah.read_run(v) for k, v in names.items()}
    sc = {k: np.array([ah.cap_recall([t for t, _ in runs[k][q][:10]], L, q, caps[q]) for q in ans]) for k in names}
    out.append(f"\n=== MCP held-out ({len(ans)} answerable requests), capability recall@10, final labels ===")
    for k in names:
        jd = np.mean([np.mean([(q, t) in keys for t, _ in runs[k][q][:10]]) for q in ans])
        out.append(f"  {k:12s} {sc[k].mean():.3f}   judged@10 {jd:.3f}")
    compare(out, sc, [("concat", "hybrid"), ("concat", "split"), ("split", "hybrid")], perm_test)
    sys.path.pop(0)


def toollens(out):
    sys.path.insert(0, str(ROOT / "src"))
    for m in ["bm25", "fusion", "run_bm25", "run_dense", "significance", "toollens"]:
        sys.modules.pop(m, None)
    import toollens as tl
    from bm25 import BM25
    from fusion import rrf
    from run_bm25 import stem_tokens
    from run_dense import QUERY_PREFIX, Encoder
    from significance import perm_test
    corpus, qrels, sample, subs = tl.load()
    ids = np.array([c["_id"] for c in corpus])
    bm = BM25([c["text"] for c in corpus], tokenizer=stem_tokens)
    enc, dvec = Encoder(), np.load(tl.D / "emb_bge_small.npy")
    rank = lambda text: rrf([list(ids[np.argsort(-np.array(bm.scores(text)))[:100]]),
                             list(ids[np.argsort(-(dvec @ enc.encode([QUERY_PREFIX + text])[0]))[:100]])])
    per = collections.defaultdict(dict)
    for sid, qid, text in sample:
        per["concat"][sid] = tl.metrics(rank(" ".join(subs.get(sid) or [text])), qrels[qid])["R@10"]
    prev = {}
    for i, line in enumerate((ROOT / "results" / "toollens_perquery.tsv").open(encoding="utf-8")):
        p = line.rstrip("\n").split("\t")
        if i == 0:
            head = p
            continue
        prev[p[0]] = dict(zip(head, p))
    sids = [s for s, _, _ in sample]
    sc = {"concat": np.array([per["concat"][s] for s in sids])}
    for k, col in [("hybrid", "hybrid:R@10"), ("split", "decomp_hybrid:R@10"), ("split+whole", "decomp_whole:R@10")]:
        sc[k] = np.array([float(prev[s][col]) for s in sids])
    out.append(f"\n=== ToolLens ({len(sids)} requests), recall@10 (= capability recall@10), dataset labels ===")
    for k in ["hybrid", "split", "split+whole", "concat"]:
        out.append(f"  {k:12s} {sc[k].mean():.3f}")
    compare(out, sc, [("concat", "hybrid"), ("concat", "split"), ("split", "hybrid")], perm_test)
    sys.path.pop(0)


if __name__ == "__main__":
    part = sys.argv[1] if len(sys.argv) > 1 else None
    if part is None:   # each collection in its own process: dev and held-out have same-named modules
        text = []
        for p in ["dev", "heldout", "toollens"]:
            r = subprocess.run([sys.executable, __file__, p], capture_output=True, text=True, encoding="utf-8")
            if r.returncode:
                print(r.stderr); sys.exit(1)
            text.append(r.stdout.rstrip())
        text = __doc__.split("Usage")[0].strip() + "\n\n" + "\n".join(text)
        (ROOT / "results" / "concat_control.txt").write_text(text + "\n", encoding="utf-8")
        print(text)
    else:
        out = []
        {"dev": dev, "heldout": heldout, "toollens": toollens}[part](out)
        print("\n".join(out))
