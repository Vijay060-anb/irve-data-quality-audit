import re
import unicodedata
import pandas as pd

df = pd.read_csv("data/irve_clean.csv", low_memory=False, dtype={"departement": str})

# 1. Automatic normalisation
SUFFIXES = r"\b(sas|sasu|sarl|sa|gmbh|b\.?v\.?|s\.?a\.?|france|group|groupe)\b"
def normalise(name):
    s = str(name).split(" | ")[0]                       # drop " | FR*XXX"
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()  # remove accents
    s = s.lower()
    s = re.sub(r"\(.*?\)", " ", s)                       # drop text in brackets
    s = re.sub(SUFFIXES, " ", s)                         # drop legal suffixes
    s = re.sub(r"[^a-z0-9]", "", s)                      # keep letters and digits
    return s

df["op_key"] = df["nom_operateur"].map(normalise)

# 2. Manual mapping for variants the rules can't catch
MANUAL = {
    "greenfluxassets": "greenflux",
    "drivecopartnernetwork": "driveco",
    "soregiesmobilites": "soregies",
    "zeencoemobility": "zeenco",
    "totalenergieschargingservices": "totalenergies",
    "totalchargingservices": "totalenergies",
    "totalenergie": "totalenergies",
    "normatechlodmi": "normatech",
    "lmsinformatique": "lms",
    "bornevoconnect": "bornevo",
    "eranovumemobility": "eranovum",
    "eranovumemobilityfrance": "eranovum",
    "anyossecurecharge": "anyos",
}
df["op_key"] = df["op_key"].replace(MANUAL)

# 3. Flag placeholder names
PLACEHOLDERS = {"pasditinerance", "societey", "missing", "nan", "", "test"}
df["op_name_invalid"] = df["op_key"].isin(PLACEHOLDERS)

# 4. One display name per company (most common spelling)
display = (df.assign(orig=df["nom_operateur"].astype(str).str.split(" | ", regex=False).str[0].str.strip())
             .groupby("op_key")["orig"]
             .agg(lambda s: s.value_counts(dropna=False).index[0] if len(s) else None))
df["operator_clean"] = df["op_key"].map(display)

# Report
print("Original names:", df["nom_operateur"].nunique())
print("Clean companies:", df.loc[~df["op_name_invalid"], "op_key"].nunique())
print("Rows with invalid operator name:", int(df["op_name_invalid"].sum()))

# Save a mapping table and the cleaned file
(df.groupby(["nom_operateur", "operator_clean"]).size().rename("points")
   .reset_index().sort_values("operator_clean")
   .to_csv("data/operator_mapping.csv", index=False))
df.to_csv("data/irve_clean_ops.csv", index=False)
