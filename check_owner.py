import pandas as pd

off = pd.read_csv("data/irve_official.csv", low_memory=False,
                  usecols=["nom_amenageur", "nom_operateur", "datagouv_organization_or_owner"])
own = off["nom_amenageur"].fillna("").str.lower()

# Keywords for the public bodies with refused files
SEARCH = {
    "Finistère (SDEF)": ["finistere", "finistère", "sdef"],
    "Aisne (USEDA)": ["aisne", "useda"],
    "Indre-et-Loire (SIEIL)": ["indre-et-loire", "indre et loire", "sieil"],
    "Cannes Lérins": ["cannes", "lerins", "lérins"],
    "Rouen": ["rouen"],
    "Eoliberty": ["eoliberty"],
    "Recharger Mon Auto": ["recharger mon auto"],
}
for name, words in SEARCH.items():
    m = own.str.contains("|".join(words), regex=True)
    print(f"\n{name}: {int(m.sum())} points in the official file as OWNER")
    if m.any():
        print("  published by:", off.loc[m, "datagouv_organization_or_owner"].value_counts().head(3).to_dict())
        print("  operated by: ", off.loc[m, "nom_operateur"].value_counts().head(3).to_dict())
