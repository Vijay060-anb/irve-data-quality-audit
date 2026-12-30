import pandas as pd

# 1. IRVE
irve = pd.read_csv("data/irve_stations.csv", low_memory=False, dtype=str)
print("IRVE rows:", len(irve))
print("  Duplicate IDs:", int(irve.duplicated("id_pdc_itinerance").sum()))
rep = irve[irve["id_pdc_itinerance"].duplicated(keep=False)]
g = rep.groupby("id_pdc_itinerance")
print("  Repeated IDs:", g.ngroups)
for col in ["datagouv_dataset_id", "puissance_nominale", "adresse_station",
            "nom_operateur", "consolidated_latitude"]:
    print(f"  {col} differs in:", int((g[col].nunique(dropna=False) > 1).sum()))
print("  Max copies of one ID:", int(g.size().max()))

# 2. Electric cars
ev = pd.read_csv("data/ev_cars_communes.csv", encoding="latin-1", dtype=str)
print("\nEV rows:", len(ev))
print("  Duplicate commune+date:", int(ev.duplicated(["CODGEO", "DATE_ARRETE"]).sum()))

# 3. Population
pop = pd.read_csv("data/population_departements.csv", dtype=str)
print("\nPopulation rows:", len(pop))
print("  Duplicate département codes:", int(pop["code_departement"].duplicated().sum()))
