import pandas as pd

c = pd.read_csv("data/irve_clean.csv", low_memory=False, dtype=str)
print("Points:", len(c))

# 1. Missing % per column
print("\n1. MISSING % (top 12)")
print((c.isna().mean() * 100).round(1).sort_values(ascending=False).head(12).to_string())

# 2. GPS outside France, Belgian rows, government's own GPS flag
lon = pd.to_numeric(c["consolidated_longitude"], errors="coerce")
lat = pd.to_numeric(c["consolidated_latitude"], errors="coerce")
mainland = lon.between(-5.5, 9.7) & lat.between(41.2, 51.2)
overseas = (lat.between(15.8, 16.6) & lon.between(-61.9, -61.0)) | \
           (lat.between(14.3, 14.95) & lon.between(-61.3, -60.75)) | \
           (lat.between(2.0, 6.0) & lon.between(-54.7, -51.5)) | \
           (lat.between(-21.5, -20.8) & lon.between(55.1, 55.9)) | \
           (lat.between(-13.1, -12.6) & lon.between(44.9, 45.4))
outside = ~(mainland | overseas)
gov_bad = c["consolidated_is_lon_lat_correct"].astype(str).str.lower() == "false"
print("\n2. GPS")
print("  Outside France (our check):", int(outside.sum()))
print("  Flagged incorrect by the government:", int(gov_bad.sum()))
print("  Both:", int((outside & gov_bad).sum()),
      "| Only ours:", int((outside & ~gov_bad).sum()),
      "| Only theirs:", int((~outside & gov_bad).sum()))
print("  Eupen (Belgium) rows:", int(c["adresse_station"].str.contains("Eupen", na=False).sum()))
print("  Outside France by operator:", c.loc[outside, "nom_operateur"].value_counts().head(5).to_dict())

# 3. Hidden duplicates
d = c.groupby(["nom_station", "adresse_station"])["id_station_itinerance"].nunique()
print("\n3. HIDDEN DUPLICATES")
print("  Same name + address, different station IDs:", int((d > 1).sum()))

# 4. nbre_pdc vs counted rows
st = c.groupby("id_station_itinerance").agg(rows=("id_pdc_itinerance", "count"),
                                            nbre=("nbre_pdc", "first"),
                                            deps=("departement", "nunique"))
st["nbre"] = pd.to_numeric(st["nbre"], errors="coerce")
print("\n4. STATIONS")
print("  Stations:", len(st))
print("  nbre_pdc != counted rows:", int((st["nbre"] != st["rows"]).sum()))

# 5. One station spread over several départements
print("\n5. STATION IN SEVERAL DÉPARTEMENTS:", int((st["deps"] > 1).sum()))
print(st[st["deps"] > 1].sort_values("deps", ascending=False).head(5).to_string())

# 6. SIREN format + checksum
s = c["siren_amenageur"].dropna().str.replace(r"\s|\.0$", "", regex=True)
def luhn_ok(x):
    t = 0
    for i, ch in enumerate(reversed(x)):
        n = int(ch)
        if i % 2:
            n *= 2
            n = n - 9 if n > 9 else n
        t += n
    return t % 10 == 0
nine = s.str.fullmatch(r"\d{9}")
print("\n6. SIREN")
print("  With SIREN:", len(s), "| Missing:", int(c["siren_amenageur"].isna().sum()))
print("  Not 9 digits:", int((~nine).sum()))
print("  Fail checksum:", int((~s[nine].map(luhn_ok)).sum()))
