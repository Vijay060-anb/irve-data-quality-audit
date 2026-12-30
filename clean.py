import pandas as pd

df = pd.read_csv("data/irve_stations.csv", low_memory=False)
report = {"rows_raw": len(df)}

# 1. Remove duplicate charging points (keep the most recently updated row)
#    Points with a real ID: one row per id_pdc_itinerance.
#    Points whose ID is "Non concerné" (or empty) all share the same value, so deduplicating
#    them on ID would delete real chargers: match them on address + GPS + power + local ID instead.
df["last_modified"] = pd.to_datetime(df["last_modified"], errors="coerce")
df = df.sort_values("last_modified")
pdc_id = df["id_pdc_itinerance"].astype(str).str.strip().str.lower()
no_id = pdc_id.isin(["non concerné", "non concerne", "nan", ""])
KEYS_NO_ID = ["adresse_station", "consolidated_latitude", "consolidated_longitude",
              "puissance_nominale", "id_pdc_local"]
with_id = df[~no_id].drop_duplicates("id_pdc_itinerance", keep="last")
without_id = df[no_id].drop_duplicates(KEYS_NO_ID, keep="last")
report["points_without_real_id"] = int(no_id.sum())
report["duplicates_removed_real_id"] = int((~no_id).sum() - len(with_id))
report["duplicates_removed_no_id"] = int(no_id.sum() - len(without_id))
df = pd.concat([with_id, without_id])
report["duplicates_removed"] = report["rows_raw"] - len(df)

# 2. Power: convert only clear watts values, flag the rest
p = pd.to_numeric(df["puissance_nominale"], errors="coerce")
COMMON_AC_KW = [2.3, 3.7, 7.4, 11, 22, 43]
kw = p / 1000
looks_like_watts = (p > 1000) & kw.round(1).isin(COMMON_AC_KW)

df["power_kw"] = p
df.loc[looks_like_watts, "power_kw"] = kw[looks_like_watts]
df["power_flag"] = None
df.loc[(p > 1000) & ~looks_like_watts, "power_flag"] = "check: >1000 kW, not a watts pattern"
df.loc[p <= 0, "power_flag"] = "missing (0 kW)"
df.loc[p <= 0, "power_kw"] = None
report["power_in_watts_fixed"] = int(looks_like_watts.sum())
report["power_over_1000_flagged"] = int(((p > 1000) & ~looks_like_watts).sum())
report["power_zero_set_missing"] = int((p <= 0).sum())

# 3. Département code (from INSEE code, else postal code, else address)
insee = df["code_insee_commune"].astype(str).str.strip()
cp = df["consolidated_code_postal"].astype(str).str.replace(".0", "", regex=False)
cp_from_address = df["adresse_station"].astype(str).str.extract(r"\b(\d{5})\b")[0]
cp = cp.where(cp.str.fullmatch(r"\d{5}"), cp_from_address)
code = insee.where(insee.str.len() == 5, None)
dep = code.str[:2]
dep = dep.where(~code.str.startswith("97", na=False), code.str[:3])
dep_cp = cp.str[:2].where(~cp.str.startswith("97", na=False), cp.str[:3])
corsica = dep_cp == "20"   # Corsica: 200xx-201xx = 2A, 202xx-206xx = 2B
dep_cp = dep_cp.where(~corsica, cp.str[:3].map(lambda x: "2A" if x in ("200", "201") else "2B"))
df["departement"] = dep.fillna(dep_cp)
df.loc[df["departement"].isin(["na", "00", "nan"]), "departement"] = None
df.loc[df["departement"] == "98", "departement"] = None   # Polynesia / New Caledonia
report["missing_departement"] = int(df["departement"].isna().sum())

# 4. Charger categories
df["is_fast_50"] = df["power_kw"] >= 50
df["is_ultra_150"] = df["power_kw"] >= 150

df.to_csv("data/irve_clean.csv", index=False)
report["rows_clean"] = len(df)
report["fast_50kw_points"] = int(df["is_fast_50"].sum())
report["ultra_150kw_points"] = int(df["is_ultra_150"].sum())
for k, v in report.items():
    print(f"{k}: {v}")
