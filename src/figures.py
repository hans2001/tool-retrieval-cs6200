"""Figures for the report and slides (results/fig1_systems.png, fig2_by_type.png, fig3_per_query.png).

fig1  every fair system on the 25 MCP requests: mean capability recall@10 with a 95% bootstrap CI
      (resampling queries); filled marker = significant vs BM25 after Bonferroni (p < 0.05/13).
fig2  capability recall@10 by request type (single / multi / vague) for 5 key systems.
fig3  per-query change vs the whole-request hybrid, on MCP (25) and ToolLens (300):
      split only (top row) and split + whole request (bottom row). One bar = number of queries
      whose score changed by that amount; green = better, red = worse, grey = no change.

Usage: python src/figures.py   (needs runs/*.tsv, data/qrels_draft.tsv, results/toollens_perquery.tsv)
"""
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker
import numpy as np

from evaluate import load_qrels, load_queries, load_run, per_query
from significance import perm_test

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "results"
QRELS = ROOT / "data" / "qrels_draft.tsv"

# palette checked with the dataviz validator (light mode, all pairs pass): tool / dense / query side
GREY, TOOL, DENSE, QUERY = "#8C96A0", "#C76B1E", "#7E57C2", "#00897B"
WIN, LOSS, TIE = "#00897B", "#C0392B", "#B4BEC8"
INK, INK2, GRID = "#1E2B37", "#4A5866", "#DDE3E8"
plt.rcParams.update({"font.family": ["Calibri", "DejaVu Sans"], "font.size": 11, "axes.edgecolor": INK2,
                     "axes.labelcolor": INK, "xtick.color": INK2, "ytick.color": INK2, "axes.titlecolor": INK})

# (run, label, group colour) - the 13 fair systems; informed decomposition is an upper bound, left out
SYSTEMS = [
    ("bm25_base", "BM25 (baseline)", GREY),
    ("bm25_stem", "+ stemming", TOOL),
    ("bm25_stem_srv", "+ server text", TOOL),
    ("bm25_srv_cap", "+ server text, max 2 per server", TOOL),
    ("dense", "Dense (bge-small)", DENSE),
    ("dense_srv", "Dense + server text", DENSE),
    ("hybrid", "Hybrid = BM25 + dense (RRF)", DENSE),
    ("hybrid_cap", "Hybrid, max 2 per server", DENSE),
    ("bm25_thes", "+ thesaurus (optimistic)", QUERY),
    ("bm25_rm3", "+ RM3 feedback", QUERY),
    ("decomp_bm25_blind", "Split request (BM25)", QUERY),
    ("decomp_hybrid_blind", "Split request (hybrid)", QUERY),
    ("decomp_whole_blind", "Split + whole request", QUERY),
]


def mcp_scores():
    queries, qrels = load_queries(), load_qrels(QRELS)
    qids = list(queries)
    sc = {r: np.array([per_query(load_run(ROOT / "runs" / f"{r}.tsv"), queries, qrels)[q]["capR@10"] for q in qids])
          for r, _, _ in SYSTEMS}
    return queries, qids, sc


def boot_ci(x, n=20000, seed=0):
    rng = np.random.default_rng(seed)
    m = x[rng.integers(0, len(x), (n, len(x)))].mean(1)
    return np.percentile(m, [2.5, 97.5])


def clean(ax):
    for s in ["top", "right"]:
        ax.spines[s].set_visible(False)


def heldout_scores():
    import csv
    rows = list(csv.DictReader(open(ROOT / "heldout" / "results" / "perquery.tsv", encoding="utf-8"), delimiter="\t"))
    return {r: np.array([float(x[r]) for x in rows]) for r, _, _ in SYSTEMS}


def forest(ax, sc, n, title):
    base = sc["bm25_base"]
    ys = np.arange(len(SYSTEMS))[::-1]
    for y, (r, label, col) in zip(ys, SYSTEMS):
        m, (lo, hi) = sc[r].mean(), boot_ci(sc[r])
        p = 1.0 if r == "bm25_base" else perm_test(sc[r], base)
        sig = p < 0.05 / 13
        ax.plot([lo, hi], [y, y], color=col, lw=2, solid_capstyle="round")
        ax.plot(m, y, "o", ms=8, color=col, mfc=col if (sig or r == "bm25_base") else "white", mew=2)
        ax.text(1.04, y, f"{m:.2f}" + ("" if r == "bm25_base" else f"  p={p:.4f}" if p < 0.01 else f"  p={p:.2f}"),
                va="center", fontsize=11, color=INK)
    ax.axvline(base.mean(), color=GREY, ls="--", lw=1)
    ax.set_yticks(ys, [l for _, l, _ in SYSTEMS], fontsize=12.5)
    ax.set_xlim(0, 1.03)
    ax.tick_params(axis="x", labelsize=11)
    ax.set_xlabel(f"Capability recall@10 (mean of {n} requests;" + "\n" + "line = 95% CI)", fontsize=12)
    ax.set_title(title, loc="left", fontsize=13.5)
    ax.grid(axis="x", color=GRID, lw=0.6); ax.set_axisbelow(True); clean(ax)


def fig1(sc):
    """Both MCP sets side by side: replaces the per-system results tables in the report."""
    ho = heldout_scores()
    fig, (a, b) = plt.subplots(1, 2, figsize=(11, 6.4), sharey=True, gridspec_kw={"wspace": 0.5})
    forest(a, sc, 25, "(a) Development set (25 requests)")
    forest(b, ho, 40, "(b) Held-out set (40 answerable requests)")
    handles = [plt.Line2D([], [], marker="o", ls="", color=c, mfc=c, ms=8, label=t)
               for t, c in [("baseline", GREY), ("tool side (add text to tools)", TOOL),
                            ("dense / hybrid", DENSE), ("query side (change the request)", QUERY)]]
    handles.append(plt.Line2D([], [], marker="o", ls="", color=INK2, mfc="white", mew=2, ms=8,
                              label="hollow = not significant vs BM25 (p ≥ 0.0038, Bonferroni)"))
    fig.legend(handles=handles, loc="lower center", bbox_to_anchor=(0.5, -0.13), ncol=2, frameon=False, fontsize=12)
    fig.savefig(OUT / "fig1_systems.png", dpi=200, bbox_inches="tight"); plt.close(fig)


def fig2(queries, qids, sc):
    pick = [("bm25_base", "BM25", GREY, None), ("bm25_stem_srv", "+ server text", TOOL, None),
            ("hybrid", "Hybrid", DENSE, None), ("decomp_hybrid_blind", "Split request", QUERY, None),
            ("decomp_whole_blind", "Split + whole", QUERY, "//")]
    types = [("single", "Single ability"), ("multi", "Multi ability"), ("vague", "Vague goal")]
    fig, ax = plt.subplots(figsize=(8, 4.2))
    w = 0.16
    for i, (r, label, col, hatch) in enumerate(pick):
        vals = [sc[r][[queries[q]["type"] == t for q in qids]].mean() for t, _ in types]
        xs = np.arange(3) + (i - 2) * w
        ax.bar(xs, vals, w * 0.88, color=col if not hatch else "white", edgecolor=col, hatch=hatch, lw=1.5,
               label=label)
        for x, v in zip(xs, vals):
            ax.text(x, v + 0.02, f"{v:.2f}", ha="center", fontsize=8.5, color=INK)
    n = {t: sum(queries[q]["type"] == t for q in qids) for t, _ in types}
    ax.set_xticks(range(3), [f"{l}\n(n = {n[t]})" for t, l in types])
    ax.set_ylim(0, 1.12); ax.set_ylabel("Capability recall@10")
    ax.grid(axis="y", color=GRID, lw=0.6); ax.set_axisbelow(True); clean(ax)
    ax.legend(ncol=5, frameon=False, fontsize=9.5, loc="upper center", bbox_to_anchor=(0.5, -0.17))
    fig.savefig(OUT / "fig2_by_type.png", dpi=200, bbox_inches="tight"); plt.close(fig)


def hist(ax, d, title, ylabel):
    edges = np.arange(-1.05, 1.06, 0.1)
    cnt, _ = np.histogram(d, edges)
    mids = (edges[:-1] + edges[1:]) / 2
    cols = [WIN if m > 0.04 else LOSS if m < -0.04 else TIE for m in mids]
    ax.bar(mids, cnt, 0.09, color=cols)
    w, t, l = (d > 1e-9).sum(), (np.abs(d) <= 1e-9).sum(), (d < -1e-9).sum()
    ax.set_title(title, loc="left", fontsize=11)
    ax.text(0.02, 0.95, f"better {w} · same {t} · worse {l}\nmean change {d.mean():+.3f}",
            transform=ax.transAxes, va="top", fontsize=10, color=INK)
    ax.set_xlim(-1.05, 1.05); ax.set_ylim(0, cnt.max() * 1.3); ax.set_ylabel(ylabel)
    ax.yaxis.set_major_locator(matplotlib.ticker.MaxNLocator(integer=True))
    ax.grid(axis="y", color=GRID, lw=0.6); ax.set_axisbelow(True); clean(ax)


def fig3(sc):
    import csv
    rows = list(csv.DictReader(open(OUT / "toollens_perquery.tsv", encoding="utf-8"), delimiter="\t"))
    tl = {k: np.array([float(r[f"{k}:R@10"]) for r in rows]) for k in ["hybrid", "decomp_hybrid", "decomp_whole"]}
    fig, axs = plt.subplots(2, 2, figsize=(9.5, 6.2), sharex=True)
    hist(axs[0, 0], sc["decomp_hybrid_blind"] - sc["hybrid"], "(a) MCP development (25 requests): split only", "Requests")
    hist(axs[0, 1], tl["decomp_hybrid"] - tl["hybrid"], "(b) ToolLens (300 requests): split only", "Requests")
    hist(axs[1, 0], sc["decomp_whole_blind"] - sc["hybrid"], "(c) MCP development: split + whole request", "Requests")
    hist(axs[1, 1], tl["decomp_whole"] - tl["hybrid"], "(d) ToolLens: split + whole request", "Requests")
    axs[1, 0].set_xlabel("Change per request vs whole-request hybrid\n(capability recall@10)")
    axs[1, 1].set_xlabel("Change per request vs whole-request hybrid\n(recall@10 = capability recall)")
    fig.tight_layout()
    fig.savefig(OUT / "fig4_per_query.png", dpi=200, bbox_inches="tight"); plt.close(fig)


def fig4():
    """Held-out test set (heldout/): capability recall@10 by number of needed abilities + per-request change."""
    import csv
    rows = list(csv.DictReader(open(ROOT / "heldout" / "results" / "perquery.tsv", encoding="utf-8"), delimiter="\t"))
    col = lambda k, rs=rows: np.array([float(r[k]) for r in rs])
    pick = [("bm25_base", "BM25", GREY, None), ("hybrid", "Hybrid", DENSE, None),
            ("decomp_hybrid_blind", "Split request", QUERY, None), ("decomp_whole_blind", "Split + whole", QUERY, "//")]
    strata = [("n1", "1 ability"), ("n2", "2"), ("n3", "3"), ("n4+", "4–5"), ("all", "All 40")]
    fig, (ax, bx) = plt.subplots(1, 2, figsize=(11, 4.2), gridspec_kw={"width_ratios": [1.7, 1]})
    w = 0.2
    for i, (r, label, c, hatch) in enumerate(pick):
        vals = [col(r).mean() if s == "all" else col(r, [x for x in rows if x["stratum"] == s]).mean() for s, _ in strata]
        xs = np.arange(len(strata)) + (i - 1.5) * w
        ax.bar(xs, vals, w * 0.88, color=c if not hatch else "white", edgecolor=c, hatch=hatch, lw=1.5, label=label)
        for x, v in zip(xs, vals):
            ax.text(x, v + 0.02, f"{v:.2f}", ha="center", fontsize=7.5, color=INK)
    ax.set_xticks(range(len(strata)), [l + "\n(n = " + str(sum(x["stratum"] == s for x in rows) if s != "all" else len(rows)) + ")"
                                      for s, l in strata])
    ax.set_xlabel("Number of abilities the request needs"); ax.set_ylabel("Capability recall@10")
    ax.set_ylim(0, 1.12); ax.grid(axis="y", color=GRID, lw=0.6); ax.set_axisbelow(True); clean(ax)
    ax.legend(ncol=4, frameon=False, fontsize=9, loc="upper center", bbox_to_anchor=(0.5, -0.3))
    ax.set_title("(a) By number of needed abilities", loc="left", fontsize=11.5)
    hist(bx, col("decomp_whole_blind") - col("hybrid"), "(b) Split + whole vs hybrid, per request", "Requests")
    bx.set_xlabel("Change in capability recall@10")
    fig.tight_layout()
    fig.savefig(OUT / "fig3_heldout.png", dpi=200, bbox_inches="tight"); plt.close(fig)


if __name__ == "__main__":
    queries, qids, sc = mcp_scores()
    fig1(sc); fig2(queries, qids, sc); fig3(sc); fig4()
    print("wrote", *sorted(p.name for p in OUT.glob("fig*.png")))
