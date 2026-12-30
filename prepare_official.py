import pandas as pd

off = pd.read_csv("data/irve_official.csv", low_memory=False)
print("Official rows:", len(off))

# The government's own deduplication flag
print("\ndeduplication_status:")
print(off["deduplication_status"].value_counts(dropna=False).to_string())

# Make it compatible with our scripts
off = off.rename(columns={"datagouv_last_modified": "last_modified"})
off["consolidated_code_postal"] = None   # not in the official file: clean.py falls back to the address

off.to_csv("data/irve_stations.csv", index=False)
print("\nSaved data/irve_stations.csv (official version)")
