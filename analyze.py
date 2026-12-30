import pandas as pd

# 1. Charging points per département
irve = pd.read_csv("data/irve_clean.csv", low_memory=False, dtype={"departement": str})
irve = irve.dropna(subset=["departement"])
chargers = irve.groupby("departement").agg(
    charging_points=("id_pdc_itinerance", "count"),
    stations=("id_station_itinerance", "nunique"),
    fast_50kw=("is_fast_50", "sum"),
    ultra_150kw=("is_ultra_150", "sum"),
).reset_index()

# 2. Electric cars per département (latest date)
ev = pd.read_csv("data/ev_cars_communes.csv", encoding="latin-1", dtype={"CODGEO": str}, low_memory=False)
latest_date = ev["DATE_ARRETE"].max()
ev = ev[ev["DATE_ARRETE"] == latest_date].copy()
ev["departement"] = ev["CODGEO"].str[:2]
ev.loc[ev["CODGEO"].str.startswith("97"), "departement"] = ev["CODGEO"].str[:3]
cars = ev.groupby("departement").agg(
    electric_cars=("NB_VP_RECHARGEABLES_EL", "sum"),
    all_cars=("NB_VP", "sum"),
).reset_index()

# 3. Population
pop = pd.read_csv("data/population_departements.csv", dtype={"code_departement": str})
pop = pop.rename(columns={"code_departement": "departement"})[["departement", "nom_departement", "population_municipale"]]

# 4. Join the three tables
t = pop.merge(cars, on="departement", how="left").merge(chargers, on="departement", how="left")
t = t.fillna({"charging_points": 0, "fast_50kw": 0, "ultra_150kw": 0, "stations": 0})

# 5. Indicators
t["ev_share_pct"] = 100 * t["electric_cars"] / t["all_cars"]
t["points_per_100k_people"] = 100000 * t["charging_points"] / t["population_municipale"]
t["ev_per_point"] = t["electric_cars"] / t["charging_points"]
t["ev_per_fast_point"] = t["electric_cars"] / t["fast_50kw"].replace(0, float("nan"))  # no fast charger -> empty
t = t.round(1)
t.to_csv("data/departement_summary.csv", index=False)

print("Latest electric-car date:", latest_date)
print("Départements:", len(t))
print("France: electric cars per charging point =",
      round(t["electric_cars"].sum() / t["charging_points"].sum(), 1),
      "| per fast (50kW+) point =", round(t["electric_cars"].sum() / t["fast_50kw"].sum(), 1))

print("\nNo fast charger at all:", t.loc[t["fast_50kw"] == 0, "nom_departement"].tolist())
cols = ["departement", "nom_departement", "electric_cars", "fast_50kw", "ev_per_fast_point", "ev_share_pct"]
print("\nMOST UNDER-SERVED (electric cars per fast charger, highest first):")
print(t.sort_values("ev_per_fast_point", ascending=False)[cols].head(10).to_string(index=False))
print("\nBEST SERVED (lowest first):")
print(t.sort_values("ev_per_fast_point")[cols].head(5).to_string(index=False))
