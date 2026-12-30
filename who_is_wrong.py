import pandas as pd

m = pd.read_csv("data/dep_mismatch.csv", low_memory=False, dtype=str)

# Département from the postal code written in the address
cp = m["adresse_station"].str.extract(r"\b(\d{5})\b")[0]
dep_addr = cp.str[:2].where(~cp.str.startswith("97", na=False), cp.str[:3])
corsica = dep_addr == "20"
dep_addr = dep_addr.where(~corsica, cp.str[:3].map(lambda x: "2A" if x in ("200", "201") else "2B"))
m["dep_from_address"] = dep_addr

m["verdict"] = "unclear (no postal code in address)"
m.loc[m["dep_from_address"] == m["dep_from_gps"], "verdict"] = "CODE wrong (address agrees with GPS)"
m.loc[m["dep_from_address"] == m["departement"], "verdict"] = "GPS wrong (address agrees with code)"
m.loc[m["dep_from_address"].notna() &
      (m["dep_from_address"] != m["dep_from_gps"]) &
      (m["dep_from_address"] != m["departement"]), "verdict"] = "all three disagree"

print("WHO IS WRONG?")
print(m["verdict"].value_counts().to_string())

print("\nBy operator (top 6):")
print(pd.crosstab(m["nom_operateur"], m["verdict"])
        .loc[m["nom_operateur"].value_counts().head(6).index].to_string())

print("\nTesla examples:")
t = m[m["nom_operateur"].str.contains("tesla", case=False, na=False)]
print(t[["nom_station", "adresse_station", "code_insee_commune",
         "departement", "dep_from_gps", "dep_from_address"]].head(8).to_string(index=False))

m.to_csv("data/dep_mismatch_verdict.csv", index=False)
