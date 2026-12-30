import pandas as pd

card = pd.read_csv("data/operator_scorecard.csv", index_col=0)
st = pd.read_csv("data/station_rebuild.csv", index_col=0)
df = pd.read_csv("data/irve_clean_ops.csv", low_memory=False, dtype=str,
                 usecols=["operator_clean", "id_station_itinerance"])

# Reason for each point = reason of its station ("Non concerné" / no ID -> not checked = OK)
df["reason"] = df["id_station_itinerance"].map(st["reason"]).fillna("OK")
REAL = ["fewer points than declared", "more points than declared"]
STYLE = ["ID split (site total matches)", "nbre_pdc = 1 on every point", "nbre_pdc missing"]
df["real_err"] = df["reason"].isin(REAL)
df["style_err"] = df["reason"].isin(STYLE)

g = df.groupby("operator_clean")
card["real_mismatch_pct"] = (100 * g["real_err"].mean()).round(1)
card["style_mismatch_pct"] = (100 * g["style_err"].mean()).round(1)

# Fair consistency: real errors count fully, ID style only 25%
card["consistency_fair"] = (100 - card["real_mismatch_pct"]
                            - 0.25 * card["style_mismatch_pct"]).round(1)
card["overall_fair"] = card[["completeness_score", "correctness_score",
                             "consistency_fair"]].mean(axis=1).round(1)

big = card[card["points"] >= 500].copy()
big["rank_old"] = big["overall_score"].rank(ascending=False, method="min").astype(int)
big["rank_fair"] = big["overall_fair"].rank(ascending=False, method="min").astype(int)
big["moved"] = big["rank_old"] - big["rank_fair"]

cols = ["points", "consistency_score", "consistency_fair", "overall_score",
        "overall_fair", "rank_old", "rank_fair", "moved"]
print("BIGGEST WINNERS (old -> fair consistency)")
print(big.sort_values("moved", ascending=False)[cols].head(8).to_string())
print("\nBIGGEST LOSERS")
print(big.sort_values("moved")[cols].head(5).to_string())
print("\nNEW BOTTOM 10 (fair score)")
print(big.sort_values("overall_fair")[cols].head(10).to_string())
print("\nRank correlation old vs fair:",
      round(big["rank_old"].corr(big["rank_fair"], method="spearman"), 2))

card.to_csv("data/operator_scorecard_fair.csv")
print("\nSaved data/operator_scorecard_fair.csv")
