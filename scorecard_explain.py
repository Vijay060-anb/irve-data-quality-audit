import pandas as pd

c = pd.read_csv("data/operator_scorecard.csv", index_col=0)
big = c[c["points"] >= 500].copy()

LABELS = {
    "miss_power_pct": "missing power", "miss_price_pct": "missing price",
    "miss_insee_pct": "missing commune code", "miss_date_pct": "missing opening date",
    "miss_siren_pct": "missing owner SIREN", "fake_code_pct": "fake commune code",
    "code_vs_gps_pct": "code vs GPS conflict", "gps_outside_pct": "GPS outside France",
    "power_suspect_pct": "power > 1000 kW", "bad_siren_pct": "invalid SIREN",
    "nbre_mismatch_pct": "station size mismatch",
}
checks = list(LABELS)

# 1. Main problem of each big operator
big["main_problem"] = big[checks].idxmax(axis=1).map(LABELS)
big["main_problem_pct"] = big[checks].max(axis=1)
print("MAIN PROBLEM PER OPERATOR (500+ points, worst overall score first)")
print(big.sort_values("overall_score")[["points", "overall_score", "main_problem", "main_problem_pct"]]
        .head(15).to_string())

# 2. How common is each problem across operators?
print("\nHOW MANY BIG OPERATORS HAVE EACH PROBLEM ON > 50% OF THEIR POINTS")
print((big[checks] > 50).sum().rename(LABELS).sort_values(ascending=False).to_string())

# 3. Sensitivity: does the ranking change with other weights?
w_equal = big[["completeness_score", "correctness_score", "consistency_score"]].mean(axis=1)
w_truth = (0.25 * big["completeness_score"] + 0.5 * big["correctness_score"]
           + 0.25 * big["consistency_score"])
rank_equal = w_equal.rank(ascending=False)
rank_truth = w_truth.rank(ascending=False)
print("\nSENSITIVITY (equal weights vs correctness x2)")
print("Rank correlation:", round(rank_equal.corr(rank_truth, method="spearman"), 2))
moves = (rank_equal - rank_truth).abs().sort_values(ascending=False).head(5)
print("Biggest rank changes:", {k: int(v) for k, v in moves.items()})

big.to_csv("data/operator_scorecard_explained.csv")
print("\nSaved data/operator_scorecard_explained.csv")