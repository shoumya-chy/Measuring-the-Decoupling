"""
build_index.py — reproduce the Implementation-Gap Index (expert-coded, two coders).

Reads the released data files and reproduces the paper's core results:
  * the two-coder mean ambition axis and the capacity axis (World Bank WGI),
  * the implementation gap and the six-country facade group,
  * inter-rater reliability (Cohen's kappa),
  * Spearman correlations of the gap with structural variables,
  * Monte Carlo rank-stability,
  * the four figures.

Usage:  python src/build_index.py
Requires: pandas, numpy, scipy, scikit-learn, matplotlib  (see requirements.txt)

The structural panel (data/structural_data_worldbank.csv) was pulled from the
World Bank API; to refresh it, see notebooks/Implementation_Gap_Index_analysis_v3.ipynb.
"""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import spearmanr, rankdata
from sklearn.metrics import cohen_kappa_score

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(HERE, "data")
FIG = os.path.join(HERE, "figures")
os.makedirs(FIG, exist_ok=True)
DIMS = ["human_rights", "transparency", "accountability",
        "data_governance", "inclusion", "environment"]


def load():
    c1 = pd.read_csv(os.path.join(DATA, "expert_coding_coder1.csv"), index_col=0)[DIMS].astype(float)
    c2 = pd.read_csv(os.path.join(DATA, "expert_coding_coder2.csv"), index_col=0)[DIMS].astype(float)
    c2 = c2.loc[c1.index]
    st = pd.read_csv(os.path.join(DATA, "structural_data_worldbank.csv"), index_col=0)
    return c1, c2, st


def main():
    c1, c2, st = load()

    # --- inter-rater reliability ---
    kw = cohen_kappa_score(c1.values.ravel().astype(int),
                           c2.values.ravel().astype(int), weights="quadratic")
    within1 = (np.abs(c1.values - c2.values) <= 1).mean() * 100
    country_rho = spearmanr(c1.mean(1), c2.mean(1)).correlation
    print(f"Inter-rater: quadratic-weighted kappa = {kw:.2f}; "
          f"{within1:.0f}% of cells within one point; "
          f"country-level Spearman = {country_rho:.2f}")

    # --- ambition (mean of two coders, 0-100) and capacity (mean WGI, 0-100) ---
    ambition = ((c1 + c2) / 2).mean(1) / 3 * 100
    capacity = st.loc[c1.index, ["rule_of_law", "govt_effectiveness",
                                 "regulatory_quality"]].astype(float).mean(1)
    R = pd.DataFrame({"ambition": ambition, "capacity": capacity})
    R["gap"] = R.ambition - R.capacity
    R = R.sort_values("gap", ascending=False)
    R.round(1).to_csv(os.path.join(DATA, "igi_results.csv"))
    print("\nImplementation-Gap Index (two-coder mean):")
    print(R.round(0).to_string())
    print("Facade countries (gap > 0):", int((R.gap > 0).sum()))

    # --- structural correlations ---
    print("\nGap vs structural variables (Spearman):")
    for v in ["credit_pct_gdp", "regulatory_quality", "govt_effectiveness",
              "gdp_pc_usd", "internet_pct", "rule_of_law"]:
        rho, p = spearmanr(st.loc[R.index, v].astype(float), R.gap)
        print(f"  {v:20s} rho = {rho:+.2f}  p = {p:.4f}")

    # --- Monte Carlo rank stability ---
    M = ((c1 + c2) / 2).loc[R.index].values
    cap = R.capacity.values
    rng = np.random.default_rng(42)
    ranks = np.zeros((3000, len(R)))
    for i in range(3000):
        w = rng.dirichlet(np.ones(6))
        a = (M * w).sum(1) / 3 * 100
        ranks[i] = rankdata(-(a - cap))
    med = np.median(ranks, 0)
    top = R.index[np.argmin(med)]
    print(f"\nMonte Carlo (3,000 draws): most-façade country = {top} "
          f"(median rank {med.min():.0f}).")

    # --- figures ---
    _quadrant(R); _gapbar(R); _heatmap(R, c1, c2); _structural(R, st)
    print(f"\nFigures written to {FIG}/")


def _quadrant(R):
    plt.figure(figsize=(7.5, 6)); lim = [15, 95]
    plt.fill_between(lim, lim, 95, color="#f3c9c9", alpha=0.4)
    plt.plot(lim, lim, "--", color="#888")
    plt.scatter(R.capacity, R.ambition, s=70, color="#1F3864", zorder=3)
    for c in R.index:
        plt.annotate(c, (R.capacity[c], R.ambition[c]), fontsize=8,
                     xytext=(3, 3), textcoords="offset points")
    plt.xlabel("Enforcement capacity (mean WGI, 0-100)")
    plt.ylabel("Ambition (expert coding, two-coder mean, 0-100)")
    plt.title("Ambition vs capacity"); plt.xlim(lim); plt.ylim(lim)
    plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig_quadrant.png"), dpi=170); plt.close()


def _gapbar(R):
    Rs = R.sort_values("gap"); plt.figure(figsize=(7.5, 6))
    plt.barh(Rs.index, Rs.gap, color=["#c0392b" if g > 0 else "#27ae60" for g in Rs.gap])
    plt.axvline(0, color="#444"); plt.xlabel("Implementation gap (ambition - capacity)")
    plt.title("Implementation gap by country"); plt.tight_layout()
    plt.savefig(os.path.join(FIG, "fig_gap.png"), dpi=170); plt.close()


def _heatmap(R, c1, c2):
    Gm = (((c1 + c2) / 2).loc[R.index] / 3 * 100).sub(R.capacity, axis=0)
    plt.figure(figsize=(9, 6))
    im = plt.imshow(Gm.values, cmap="RdYlGn_r", vmin=-90, vmax=90, aspect="auto")
    plt.yticks(range(len(R)), R.index, fontsize=8)
    plt.xticks(range(6), [d.replace("_", "\n") for d in DIMS], fontsize=8)
    plt.colorbar(im, label="dimension gap"); plt.title("Per-dimension gap profiles")
    plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig_heatmap.png"), dpi=170); plt.close()


def _structural(R, st):
    fig, (a1, a2) = plt.subplots(1, 2, figsize=(10, 4.3)); g = R.gap.values
    gdp = st.loc[R.index, "gdp_pc_usd"].astype(float).values
    rq = st.loc[R.index, "regulatory_quality"].astype(float).values
    a1.scatter(gdp, g, s=55, color="#1F3864"); a1.set_xscale("log")
    m, b = np.polyfit(np.log10(gdp), g, 1)
    xs = np.linspace(np.log10(gdp.min()), np.log10(gdp.max()), 50)
    a1.plot(10**xs, m*xs+b, "--", color="#c0392b"); a1.axhline(0, color="#999", lw=.8)
    a1.set_xlabel("GDP per capita (log)"); a1.set_ylabel("gap")
    a1.set_title(f"gap vs income (rho={spearmanr(gdp, g)[0]:.2f})", fontsize=10)
    a2.scatter(rq, g, s=55, color="#1F3864")
    m, b = np.polyfit(rq, g, 1); xs = np.linspace(rq.min(), rq.max(), 50)
    a2.plot(xs, m*xs+b, "--", color="#c0392b"); a2.axhline(0, color="#999", lw=.8)
    a2.set_xlabel("Regulatory quality (WGI 0-100)"); a2.set_ylabel("gap")
    a2.set_title(f"gap vs reg. quality (rho={spearmanr(rq, g)[0]:.2f})", fontsize=10)
    plt.tight_layout(); plt.savefig(os.path.join(FIG, "fig_structural.png"), dpi=170); plt.close()


if __name__ == "__main__":
    main()
