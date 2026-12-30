import pandas as pd

df = pd.read_csv("data/irve_clean_ops.csv", low_memory=False, dtype=str)
df = df[df["id_station_itinerance"].notna() & (df["id_station_itinerance"] != "Non concerné")].copy()

# ---------- 1. Rebuild "real sites" from the ground ----------
# Same operator + same address + GPS in the same ~30 m square = one real site
lat = pd.to_numeric(df["consolidated_latitude"], errors="coerce")
lon = pd.to_numeric(df["consolidated_longitude"], errors="coerce")
df["gps_cell"] = (lat / 0.0003).round().astype("Int64").astype(str) + "_" + \
                 (lon / 0.0004).round().astype("Int64").astype(str)
df["addr_key"] = df["adresse_station"].fillna("").str.lower() \
                   .str.replace(r"[^a-z0-9]", "", regex=True)
df["site_id"] = df["operator_clean"].fillna("?") + "|" + df["addr_key"] + "|" + df["gps_cell"]

# ---------- 2. Compare each official station ID with its rows ----------
st = df.groupby("id_station_itinerance").agg(
    operator=("operator_clean", "first"),
    declared=("nbre_pdc", "first"),
    rows=("id_pdc_itinerance", "count"),
    site_id=("site_id", "first"))
st["declared"] = pd.to_numeric(st["declared"], errors="coerce")
site_rows = df.groupby("site_id").size()
site_ids = df.groupby("site_id")["id_station_itinerance"].nunique()
st["site_rows"] = st["site_id"].map(site_rows)
st["ids_on_site"] = st["site_id"].map(site_ids)

# ---------- 3. Why does a station not match? ----------
def reason(r):
    if r["declared"] == r["rows"]:
        return "OK"
    if pd.isna(r["declared"]):
        return "nbre_pdc missing"
    if r["ids_on_site"] > 1 and r["declared"] == r["site_rows"]:
        return "ID split (site total matches)"
    if r["declared"] == 1 and r["rows"] > 1:
        return "nbre_pdc = 1 on every point"
    if r["declared"] > r["rows"]:
        return "fewer points than declared"
    return "more points than declared"
st["reason"] = st.apply(reason, axis=1)

print("STATIONS BY REASON (all operators)")
print(st["reason"].value_counts().to_string())

print("\nPOINTS IN MISMATCHED STATIONS BY REASON")
pts = df["id_station_itinerance"].map(st["reason"])
print(pts[pts != "OK"].value_counts().to_string())

# ---------- 4. Per operator: real error or ID style? ----------
by_op = pd.crosstab(st["operator"], st["reason"])
by_op["stations"] = by_op.sum(axis=1)
by_op = by_op[by_op["stations"] >= 100]
by_op["mismatch_pct"] = (100 * (1 - by_op.get("OK", 0) / by_op["stations"])).round(1)
by_op["main_reason"] = by_op.drop(columns=["stations", "mismatch_pct", "OK"], errors="ignore").idxmax(axis=1)
print("\nWORST 15 OPERATORS (100+ stations): mismatch % and main reason")
print(by_op.sort_values("mismatch_pct", ascending=False)[["stations", "mismatch_pct", "main_reason"]]
        .head(15).to_string())

st.to_csv("data/station_rebuild.csv")
print("\nSaved data/station_rebuild.csv")
