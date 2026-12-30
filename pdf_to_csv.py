from pypdf import PdfReader
import re, csv

reader = PdfReader("sources/insee_population_2023.pdf")
text = "\n".join(page.extract_text() for page in reader.pages)

rows = []
for line in text.split("\n"):
    parts = line.strip().split()
    # Lines look like: "01 Ain 679 344" or "13 Bouches-du-Rhône 2 087 658"
    if not parts or not re.fullmatch(r"\d{2,3}|2A|2B", parts[0]):
        continue
    i = len(parts)
    while i > 1 and parts[i - 1].isdigit():
        i -= 1
    name, nums = " ".join(parts[1:i]), parts[i:]
    if name and nums:
        population = int("".join(nums))   # "2 087 658" -> 2087658
        rows.append([parts[0], name, population])

with open("data/population_departements.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["code_departement", "nom_departement", "population_municipale"])
    w.writerows(rows)

print("Départements:", len(rows))
print("Total population:", sum(r[2] for r in rows))