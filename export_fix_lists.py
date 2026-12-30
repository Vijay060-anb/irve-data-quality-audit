import os, re
import pandas as pd
import geopandas as gpd

os.makedirs("fix_lists", exist_ok=True)
df = pd.read_csv("data/irve_clean_ops.csv", low_memory=False, dtype=str)

# Columns to export (no contacts, no names of people); keep only those that exist
KEEP = ["id_pdc_itinerance", "id_station_itinerance", "operator_clean",
        "code_insee_commune", "consolidated_commune",
        "consolidated_latitude", "consolidated_longitude"]
KEEP = [c for c in KEEP if c in df.columns]

# ---------- département from each witness ----------
def dep_from_code(c):
    if not isinstance(c, str) or not re.fullmatch(r"\d[\dAB]\d{3}", c):
        return None
    return c[:3] if c.startswith("97") else c[:2]

def dep_from_postcode(addr):
    m = re.search(r"\b(\d{5})\b", addr) if isinstance(addr, str) else None
    if not m:
        return None
    p = m.group(1)
    if p.startswith("97"):
        return p[:3]
    if p.startswith("20"):
        return "2A" if int(p) < 20200 else "2B"
    return p[:2]

df["dep_code"] = df["code_insee_commune"].map(dep_from_code)
df["dep_address"] = df["adresse_station"].map(dep_from_postcode)

pts = gpd.GeoDataFrame(df[[]], geometry=gpd.points_from_xy(
    pd.to_numeric(df["consolidated_longitude"], errors="coerce"),
    pd.to_numeric(df["consolidated_latitude"], errors="coerce")), crs="EPSG:4326")
deps = gpd.read_file("data/departements.geojson")[["code", "geometry"]]
j = gpd.sjoin(pts, deps, how="left", predicate="within")
df["dep_gps"] = j[~j.index.duplicated()]["code"]

# ---------- List 1: placeholder commune code ----------
l1 = df[df["code_insee_commune"].isin(["01234", "00000", "99999"])].copy()
l1 = l1[KEEP + ["dep_gps", "dep_address"]]
l1.to_csv("fix_lists/1_placeholder_commune_code.csv", index=False)
print("List 1 - placeholder commune code:", len(l1), "points")
print(l1["operator_clean"].value_counts().head(5).to_string())

# ---------- List 2: commune code vs GPS conflicts, with a probable cause ----------
real = df["dep_code"].notna() & ~df["code_insee_commune"].isin(["01234", "00000", "99999"])
l2 = df[real & df["dep_gps"].notna() & (df["dep_code"] != df["dep_gps"])].copy()

def verdict(r):
    if r["dep_address"] is None:
        return "unclear (no postal code)"
    if r["dep_address"] == r["dep_gps"]:
        return "commune code probably wrong"
    if r["dep_address"] == r["dep_code"]:
        return "GPS probably wrong"
    return "all three disagree"

l2["probable_cause"] = l2.apply(verdict, axis=1)
extra = ["dep_code", "dep_gps", "dep_address", "probable_cause"]
if "consolidated_is_lon_lat_correct" in l2.columns:
    l2["official_flag_lonlat_ok"] = l2["consolidated_is_lon_lat_correct"]
    extra.append("official_flag_lonlat_ok")
l2 = l2[KEEP + extra]
l2.to_csv("fix_lists/2_commune_code_vs_gps.csv", index=False)
print("\nList 2 - commune code vs GPS conflicts:", len(l2), "points")
print(l2["probable_cause"].value_counts().to_string())
if "official_flag_lonlat_ok" in l2.columns:
    print("Official flag says lon/lat NOT correct on:",
          int((l2["official_flag_lonlat_ok"].astype(str).str.lower() == "false").sum()), "of them")

# ---------- List 3: Shell Recharge stations declaring too few points ----------
st = pd.read_csv("data/station_rebuild.csv")
l3 = st[(st["operator"] == "Shell Recharge") &
        (st["reason"] == "more points than declared")].copy()
l3["ratio"] = (l3["rows"] / l3["declared"]).round(2)
l3["exactly_double"] = l3["rows"] == 2 * l3["declared"]
l3 = l3[["id_station_itinerance", "operator", "declared", "rows", "ratio", "exactly_double"]]
l3.sort_values("ratio", ascending=False).to_csv("fix_lists/3_shell_station_sizes.csv", index=False)
print("\nList 3 - Shell stations:", len(l3), "| exactly double:", int(l3["exactly_double"].sum()))

print("\nSaved 3 files in fix_lists/")
