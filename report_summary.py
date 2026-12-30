import pandas as pd

rep = pd.read_csv("data/irve_report.csv", low_memory=False)

# 1. Files and charging points by status
summary = rep.groupby("consolidation_status").agg(
    files=("resource_id", "count"),
    charging_points=("estimated_pdc_count", "sum"),
).sort_values("charging_points", ascending=False)
print("BY STATUS")
print(summary.to_string())

# 2. Charging points NOT imported into the national base
OK = ["import_successful", "already_up_to_date", "soft_deleted", "grace_period"]
rejected = rep[~rep["consolidation_status"].isin(OK)]
print("\nFiles not imported:", len(rejected))
print("Charging points in those files:", int(rejected["estimated_pdc_count"].sum()))

# 3. Main reasons
print("\nTOP ERROR TYPES")
print(rejected["error_type"].value_counts(dropna=False).head(8).to_string())
print("\nTOP ERROR MESSAGES")
print(rejected["error_message"].value_counts().head(8).to_string())

# 4. Organisations with the most rejected charging points
print("\nTOP ORGANISATIONS (rejected charging points)")
print(rejected.groupby("datagouv_organization_or_owner")["estimated_pdc_count"]
      .sum().sort_values(ascending=False).head(10).to_string())
