import pandas as pd
import geopandas as gpd

df = pd.read_csv("data/irve_clean.csv", low_memory=False, dtype={"departement": str})
df["departement_from_code"] = df["departement"]          # keep the old value for proof

# 1. Département from the postal code written in the address
cp = df["adresse_station"].astype(str).str.extract(r"\b(\d{5})\b")[0]
dep_addr = cp.str[:2].where(~cp.str.startswith("97", na=False), cp.str[:3])
dep_addr = dep_addr.where(dep_addr != "20",
                          cp.str[:3].map(lambda x: "2A" if x in ("200", "201") else "2B"))
dep_addr = dep_addr.where(~dep_addr.isin(["98", "00"]), None)

# 2. Département from the GPS position (point-in-polygon)
pts = gpd.GeoDataFrame(df[[]], geometry=gpd.points_from_xy(
    pd.to_numeric(df["consolidated_longitude"], errors="coerce"),
    pd.to_numeric(df["consolidated_latitude"], errors="coerce")), crs="EPSG:4326")
deps = gpd.read_file("data/departements.geojson")[["code", "geometry"]]
j = gpd.sjoin(pts, deps, how="left", predicate="within")
dep_gps = j[~j.index.duplicated(keep="first")]["code"]

# 3. Département from the official commune code, only if the code is real
code = df["code_insee_commune"].astype(str).str.strip()
placeholder = code.isin(["01234", "00000", "99999"])
valid_code = code.str.fullmatch(r"\d{5}|2[AB]\d{3}") & ~placeholder
dep_code = code.str[:2].where(~code.str.startswith("97"), code.str[:3]).where(valid_code, None)

# 4. Rule: commune code first, then GPS, then postal code in the address
#    (postal codes can cross borders, e.g. Orly airport: commune in 91, postal code 94390)
df["departement"] = dep_code.fillna(dep_gps).fillna(dep_addr)
df["departement_source"] = "none"
df.loc[dep_addr.notna(), "departement_source"] = "address"
df.loc[dep_code.isna() & dep_gps.notna(), "departement_source"] = "gps"
df.loc[dep_code.notna(), "departement_source"] = "commune code"
df.loc[df["departement"].isna(), "departement_source"] = "none"

# Conflicts between code and GPS are flagged, not overwritten
df["dep_conflict"] = dep_code.notna() & dep_gps.notna() & (dep_code != dep_gps)

changed = (df["departement"] != df["departement_from_code"]) & df["departement"].notna()
print("Points:", len(df))
print("Placeholder commune code (01234 etc.):", int(placeholder.sum()))
print("Département source:", df["departement_source"].value_counts().to_dict())
print("Département changed:", int(changed.sum()))
print("Still no département:", int(df["departement"].isna().sum()))
print("Code vs GPS conflicts flagged (not changed):", int(df["dep_conflict"].sum()))
print("\nBiggest moves (old -> new):")
print(df[changed].groupby(["departement_from_code", "departement"], dropna=False).size()
        .sort_values(ascending=False).head(8).to_string())

df["is_fast_50"] = pd.to_numeric(df["power_kw"], errors="coerce") >= 50
df["is_ultra_150"] = pd.to_numeric(df["power_kw"], errors="coerce") >= 150
df.to_csv("data/irve_clean.csv", index=False)
print("\nSaved data/irve_clean.csv (old value kept in departement_from_code)")
