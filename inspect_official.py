import pandas as pd

# 1. Official static file
off = pd.read_csv("data/irve_official.csv", low_memory=False)
print("OFFICIAL FILE")
print("Rows:", len(off), "| Columns:", off.shape[1])
print("Unique charging-point IDs:", off["id_pdc_itinerance"].nunique())
print("Duplicates left:", len(off) - off["id_pdc_itinerance"].nunique())

# 2. Consolidation report
rep = pd.read_csv("data/irve_report.csv", low_memory=False)
print("\nREPORT FILE")
print("Rows:", len(rep), "| Columns:", rep.shape[1])
print("Column names:", list(rep.columns))
print("\nFirst 3 rows:")
print(rep.head(3).to_string())