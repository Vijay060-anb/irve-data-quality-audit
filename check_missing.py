import pandas as pd

rep = pd.read_csv("data/irve_report.csv", low_memory=False)
off = pd.read_csv("data/irve_official.csv", low_memory=False,
                  usecols=["datagouv_organization_or_owner", "id_pdc_itinerance"])

OK = ["import_successful", "already_up_to_date", "soft_deleted", "grace_period"]
rej = rep[~rep["consolidation_status"].isin(OK)].copy()
rej["org"] = rej["datagouv_organization_or_owner"].fillna("(no name)").str.strip().replace("", "(no name)")
off["org"] = off["datagouv_organization_or_owner"].fillna("(no name)").str.strip().replace("", "(no name)")

# Use the LARGEST refused file per organisation (not the sum), to avoid counting versions twice
refused = rej.groupby("org").agg(refused_files=("resource_id", "count"),
                                 refused_points_sum=("estimated_pdc_count", "sum"),
                                 refused_points_max=("estimated_pdc_count", "max"))
in_base = off.groupby("org").size().rename("points_in_official_file")
t = refused.join(in_base).fillna({"points_in_official_file": 0})
t["points_in_official_file"] = t["points_in_official_file"].astype(int)
t["likely_missing"] = t["points_in_official_file"] == 0
t = t.sort_values("refused_points_max", ascending=False)

print("Organisations with refused files:", len(t))
print("  of which have 0 points in the official file (as publisher):", int(t["likely_missing"].sum()))
print("Refused points, SUM of all files:", int(t["refused_points_sum"].sum()))
print("Refused points, LARGEST file per organisation:", int(t["refused_points_max"].sum()))
print("  from organisations with 0 points in the base:",
      int(t.loc[t["likely_missing"], "refused_points_max"].sum()))
print("\nTOP 15")
print(t.head(15).to_string())
t.to_csv("data/refused_vs_base.csv")
