import pandas as pd

# 1. Charging stations
irve = pd.read_csv("data/irve_stations.csv", low_memory=False)
print("=== IRVE STATIONS ===")
print("Rows:", len(irve), "| Columns:", irve.shape[1])
print("Unique stations:", irve["id_station_itinerance"].nunique())
print("Duplicate charging-point IDs:", irve["id_pdc_itinerance"].duplicated().sum())
power = pd.to_numeric(irve["puissance_nominale"], errors="coerce")
print("Power = 0 kW:", (power == 0).sum(), "| Power > 1000 kW:", (power > 1000).sum())
print("Fast chargers (>= 150 kW):", (power >= 150).sum())
print("Missing commune code:", irve["code_insee_commune"].isna().sum())

# 2. Electric cars
ev = pd.read_csv("data/ev_cars_communes.csv", encoding="latin-1", dtype={"CODGEO": str}, low_memory=False)
print("\n=== ELECTRIC CARS ===")
print("Rows:", len(ev))
print("Dates:", ev["DATE_ARRETE"].min(), "->", ev["DATE_ARRETE"].max())
latest = ev[ev["DATE_ARRETE"] == ev["DATE_ARRETE"].max()]
print("Electric cars (latest date):", latest["NB_VP_RECHARGEABLES_EL"].sum())

# 3. Population
pop = pd.read_csv("data/population_departements.csv", dtype={"code_departement": str})
print("\n=== POPULATION ===")
print("Départements:", len(pop), "| Total:", pop["population_municipale"].sum())
