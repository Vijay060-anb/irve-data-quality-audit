# IRVE data quality audit: France's national EV charging base

An independent audit of France's national charging-point base (IRVE): 184,649 charging points from 214 operators. It checks whether the data is **true**, not just well formatted, gives each operator a **data quality score**, and shows that some errors **change where new chargers would be built**.

## Key findings
- **Gaps, not lies:** 78.3% of points have no price and 43.2% no opening date, but none of the 59 large operators has a correctness error on more than half of its points.
- **A placeholder code moves 925 fast chargers:** 927 Tesla points use the non-existent commune code 01234 and are counted in the Ain. Their GPS places them in 54 other départements. Fixing them cuts the Ain's fast chargers from 1,416 to 491 (electric cars per fast charger: 22.3 → 64.3, French average 56.6).
- **Commune code vs GPS:** 935 points have a real commune code that contradicts their GPS. A third witness (the address postal code) suggests the code is wrong in 487 cases and the GPS in 218.
- **A repeated code:** the same commune code 36210 is used for 135 TotalEnergies points in 23 stations across 9 départements.
- **Station sizes:** 12,570 stations declare a size (nbre_pdc) that does not match their points. 49% are one site published under several IDs, so only 41% are real count errors. In 34 Shell Recharge stations, the points are exactly twice the declared number.
- **Robust ranking:** doubling the weight of correctness barely changes the operator ranking (Spearman 0.99).

## Method
Scripts run in this order:

| Script | What it does |
| --- | --- |
| `prepare_official.py` | Prepares the consolidated file for the pipeline |
| `clean.py` | Removes duplicates (separate rule for "Non concerné" IDs), fixes power units, finds the département |
| `fix_departement.py` | Département rule: real commune code → GPS (point-in-polygon) → address postal code; flags conflicts |
| `analyze.py` | Fast chargers and electric cars per département |
| `clean_operators.py` | Normalises 292 operator spellings to 214 operators |
| `scorecard.py` | 11 checks per point → completeness, correctness, consistency score per operator |
| `scorecard_explain.py` | Main problem per operator, problem frequency, weight sensitivity |
| `station_rebuild.py` | Rebuilds real sites (same operator + address + GPS within ~30 m) to explain size mismatches |
| `scorecard_fair.py` | Fair consistency score: real count errors in full, ID conventions at 25% |
| `export_fix_lists.py` | Exports 3 lists of anomalies with IDs only |

### Other scripts
| Script | What it does |
| --- | --- |
| `explore.py`, `inspect_official.py`, `check_ids.py` | First look at the files: rows, columns, duplicate IDs |
| `audit_official.py` | First quality checks on the official file |
| `report_summary.py` | Consolidation report: refused files and why |
| `check_missing.py`, `check_owner.py` | Are refused networks present through another publisher or owner? |
| `compare_dep.py`, `who_is_wrong.py` | Commune code vs GPS, and the address as a third witness |
| `standard_names.py` | Table of operator spellings for manual review |
| `dq_by_dep.py` | Missing values per département |
| `pdf_to_csv.py` | Turns the INSEE population PDF into a CSV |

Requirements: Python 3, pandas, geopandas, pypdf.

## Limits
- The scorecard measures how complete and coherent the data is, not whether each charger physically exists. Only 3 stations were checked in the field.
- "Probable cause" is a vote of 3 sources (commune code, GPS, address), not a confirmed error.
- Station rebuild uses a ~30 m GPS square, so very close sites can merge.
- The data quality score is not an official rating of any operator.

## Data
The data files are not included in this repository. Download them from the sources below.

Données : base nationale IRVE consolidée, transport.data.gouv.fr (téléchargée en décembre 2026) ; rapport de consolidation IRVE, transport.data.gouv.fr ; Agence ORE, voitures particulières par commune et type de recharge (mise à jour du 31/08/2026) ; Source : Insee, populations de référence 2023 ; IGN Admin Express via france-geojson. Licence Ouverte 2.0.

- [Base nationale des IRVE (consolidated)](https://www.data.gouv.fr/datasets/685965d0ab901919e14a4a1b)
- [Agence ORE: cars by commune and charging type](https://www.data.gouv.fr/fr/datasets/voitures-particulieres-immatriculees-par-commune-et-par-type-de-recharge-jeu-de-donnees-aaadata/)
- [INSEE: populations des départements en 2023](https://www.insee.fr/fr/statistiques/8680659)

This is an independent analysis, not an official publication.

## AI assistance
Code drafts and explanations were produced with the help of Claude (Anthropic). All scripts were run, checked and adapted by me on the official data; field checks, rule choices and conclusions are my own.

## Author
Vijay Anbarasu, MSc Data Science & Analytics, EPITA  
[LinkedIn](https://www.linkedin.com/in/vijay-anbarasu-96462020a/)
