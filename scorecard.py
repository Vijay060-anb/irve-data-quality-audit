import pandas as pd

df = pd.read_csv("data/irve_clean_ops.csv", low_memory=False, dtype=str)
power = pd.to_numeric(df["power_kw"], errors="coerce")

# ---------- 1. One check per charging point (True = problem) ----------
# Completeness: is the information there?
df["miss_power"] = power.isna()
df["miss_price"] = df["tarification"].isna()
df["miss_insee"] = df["code_insee_commune"].isna()
df["miss_date"] = df["date_mise_en_service"].isna()
df["miss_siren"] = df["siren_amenageur"].isna()

# Correctness: is the information true?
df["fake_code"] = df["code_insee_commune"].isin(["01234", "00000", "99999"])
df["code_vs_gps"] = df["dep_conflict"].astype(str).str.lower() == "true"
lon = pd.to_numeric(df["consolidated_longitude"], errors="coerce")
lat = pd.to_numeric(df["consolidated_latitude"], errors="coerce")
mainland = lon.between(-5.5, 9.7) & lat.between(41.2, 51.2)
overseas = (lat.between(15.8, 16.6) & lon.between(-61.9, -61.0)) | \
           (lat.between(14.3, 14.95) & lon.between(-61.3, -60.75)) | \
           (lat.between(2.0, 6.0) & lon.between(-54.7, -51.5)) | \
           (lat.between(-21.5, -20.8) & lon.between(55.1, 55.9)) | \
           (lat.between(-13.1, -12.6) & lon.between(44.9, 45.4))
df["gps_outside"] = ~(mainland | overseas)
df["power_suspect"] = power > 1000

def luhn_ok(x):
    t = 0
    for i, ch in enumerate(reversed(x)):
        n = int(ch)
        if i % 2:
            n *= 2
            n = n - 9 if n > 9 else n
        t += n
    return t % 10 == 0
s = df["siren_amenageur"].str.replace(r"\s|\.0$", "", regex=True)
df["bad_siren"] = s.notna() & ~s.fillna("").map(lambda x: x.isdigit() and len(x) == 9 and luhn_ok(x))

# Consistency: does the station's declared size match its rows?
st = df.groupby("id_station_itinerance").agg(rows=("id_pdc_itinerance", "count"),
                                             nbre=("nbre_pdc", "first"))
bad_st = st.index[pd.to_numeric(st["nbre"], errors="coerce") != st["rows"]]
df["nbre_mismatch"] = df["id_station_itinerance"].isin(bad_st) & \
                      (df["id_station_itinerance"] != "Non concerné")

COMPLETENESS = ["miss_power", "miss_price", "miss_insee", "miss_date", "miss_siren"]
CORRECTNESS = ["fake_code", "code_vs_gps", "gps_outside", "power_suspect", "bad_siren"]
CONSISTENCY = ["nbre_mismatch"]
df["any_correctness_error"] = df[CORRECTNESS].any(axis=1)

# ---------- 2. Scores per operator ----------
g = df.groupby("operator_clean")
card = pd.DataFrame({"points": g.size()})
for c in COMPLETENESS + CORRECTNESS + CONSISTENCY:
    card[c + "_pct"] = (100 * g[c].mean()).round(1)
card["completeness_score"] = (100 - card[[c + "_pct" for c in COMPLETENESS]].mean(axis=1)).round(1)
card["correctness_score"] = (100 - 100 * g["any_correctness_error"].mean()).round(1)
card["consistency_score"] = (100 - card["nbre_mismatch_pct"]).round(1)
card["overall_score"] = card[["completeness_score", "correctness_score", "consistency_score"]].mean(axis=1).round(1)
card = card.sort_values("overall_score", ascending=False)
card.to_csv("data/operator_scorecard.csv")

# ---------- 3. Report ----------
big = card[card["points"] >= 500]
cols = ["points", "completeness_score", "correctness_score", "consistency_score", "overall_score"]
print("Operators scored:", len(card), "| with 500+ points:", len(big))
print("\nTOP 10 (500+ points)")
print(big[cols].head(10).to_string())
print("\nBOTTOM 10 (500+ points)")
print(big[cols].tail(10).to_string())
print("\nAverage overall score by size:")
size = pd.cut(card["points"], [0, 50, 500, 5000, 1e9], labels=["<50", "50-500", "500-5k", ">5k"])
print(card.groupby(size, observed=True)["overall_score"].mean().round(1).to_string())
print("\nSaved data/operator_scorecard.csv")
