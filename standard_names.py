import pandas as pd

# Needs data/irve_clean_ops.csv (created by clean_operators.py)
df = pd.read_csv("data/irve_clean_ops.csv", low_memory=False, dtype=str)

# Operator code from the charging-point ID, e.g. FRFR1E... -> FR1
df["prefix"] = df["id_pdc_itinerance"].str[2:5]

# One row per (standard name, original spelling)
t = (df.groupby(["operator_clean", "nom_operateur"])
       .agg(points=("id_pdc_itinerance", "count"),
            id_prefixes=("prefix", lambda s: ", ".join(s.dropna().value_counts().index[:3])))
       .reset_index()
       .rename(columns={"operator_clean": "standard_name",
                        "nom_operateur": "original_spelling"}))

# How many spellings each company has
t["spellings_in_group"] = t.groupby("standard_name")["original_spelling"].transform("nunique")

# Empty column for your manual review: merge / keep separate
t["decision"] = ""

t = t.sort_values(["spellings_in_group", "standard_name", "points"],
                  ascending=[False, True, False])
t.to_csv("data/operator_standard_names.csv", index=False)

# Summary
multi = t[t["spellings_in_group"] > 1]
print("Standard names:", t["standard_name"].nunique())
print("Companies with more than one spelling:", multi["standard_name"].nunique())
print("Spellings in those companies:", len(multi))
print("\nTop 10 companies with several spellings:")
for name, g in list(multi.groupby("standard_name", sort=False))[:10]:
    print(f"\n{name}")
    for r in g.itertuples():
        print(f"   {r.original_spelling!r:45} {r.points:>6} points   codes: {r.id_prefixes}")
