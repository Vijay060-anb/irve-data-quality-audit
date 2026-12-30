import pandas as pd

raw = pd.read_csv("data/irve_stations.csv", low_memory=False)
clean = pd.read_csv("data/irve_clean.csv", low_memory=False, dtype={"departement": str})

# 1. How many companies
print("COMPANIES")
for col in ["nom_operateur", "nom_amenageur", "nom_enseigne"]:
    print(f"  {col}: {raw[col].nunique()}")

# 2. Duplicates (every extra copy of an ID in the raw file)
raw["is_duplicate"] = raw.duplicated("id_pdc_itinerance", keep="last")
dup_dep = raw[raw["is_duplicate"]].merge(
    clean[["id_pdc_itinerance", "departement"]], on="id_pdc_itinerance", how="left")

# 3. Per département
clean["missing_power"] = clean["power_kw"].isna()
clean["missing_insee"] = clean["code_insee_commune"].isna()
dep = clean.groupby("departement").agg(
    charging_points=("id_pdc_itinerance", "count"),
    operators=("nom_operateur", "nunique"),
    missing_power=("missing_power", "sum"),
    missing_insee=("missing_insee", "sum"))
dep["duplicates"] = dup_dep.groupby("departement").size()
dep = dep.fillna(0).astype(int)
dep["missing_power_pct"] = (100 * dep["missing_power"] / dep["charging_points"]).round(1)

print("\nFRANCE TOTAL")
print(dep[["charging_points", "duplicates", "missing_power", "missing_insee"]].sum().to_string())
print("Points with no département:", int(clean["departement"].isna().sum()))

cols = ["charging_points", "operators", "duplicates", "missing_power", "missing_power_pct", "missing_insee"]
print("\nTOP 10 BY DUPLICATES")
print(dep.sort_values("duplicates", ascending=False)[cols].head(10).to_string())
print("\nTOP 10 BY MISSING POWER")
print(dep.sort_values("missing_power", ascending=False)[cols].head(10).to_string())

dep.to_csv("data/dq_by_departement.csv")
