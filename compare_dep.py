import pandas as pd
import geopandas as gpd

# 1. Charging points with their GPS position
df = pd.read_csv("data/irve_clean.csv", low_memory=False, dtype={"departement": str})
points = gpd.GeoDataFrame(
    df,
    geometry=gpd.points_from_xy(pd.to_numeric(df["consolidated_longitude"], errors="coerce"),
                                pd.to_numeric(df["consolidated_latitude"], errors="coerce")),
    crs="EPSG:4326")

# 2. Département borders
deps = gpd.read_file("data/departements.geojson")[["code", "geometry"]]
deps = deps.rename(columns={"code": "dep_from_gps"})

# 3. Point-in-polygon: which département is each GPS point inside?
j = gpd.sjoin(points, deps, how="left", predicate="within")
j = j[~j.index.duplicated(keep="first")]          # safety: one row per point

# 4. Compare with the département from the codes / address
has_code = j["departement"].notna()
has_gps = j["dep_from_gps"].notna()
disagree = has_code & has_gps & (j["departement"] != j["dep_from_gps"])
gov_bad = j["consolidated_is_lon_lat_correct"].astype(str).str.lower() == "false"

print("Charging points:", len(j))
print("GPS inside no département:", int((~has_gps).sum()))
print("Code and GPS agree:", int((has_code & has_gps & ~disagree).sum()))
print("Code and GPS DISAGREE:", int(disagree.sum()))
print("No département from code, but GPS finds one:", int((~has_code & has_gps).sum()))
print("\nDisagreements also flagged by the government:", int((disagree & gov_bad).sum()),
      "| not flagged:", int((disagree & ~gov_bad).sum()))

print("\nTop operators with disagreements:")
print(j.loc[disagree, "nom_operateur"].value_counts().head(6).to_string())
print("\nExamples:")
print(j.loc[disagree, ["nom_operateur", "adresse_station", "departement", "dep_from_gps"]]
      .head(6).to_string(index=False))

j.loc[disagree].drop(columns="geometry").to_csv("data/dep_mismatch.csv", index=False)
print("\nSaved data/dep_mismatch.csv")
