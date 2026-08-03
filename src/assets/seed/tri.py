import json
import re
from pathlib import Path

INPUT_FILE = Path(r"C:\Users\omjay\gym\src\assets\seed\exercises.bak")
OUTPUT_FILE = Path(r"C:\Users\omjay\gym\src\assets\seed\exercises.json")

FIELDS_TO_KEEP = (
    "id",
    "name",
    "muscle",
    "rep_range",
    "select_grip",
)

# Lecture
with INPUT_FILE.open("r", encoding="utf-8") as f:
    data = json.load(f)

filtered_data = []

for item in data:
    new_item = {k: item[k] for k in FIELDS_TO_KEEP if k in item}

    # Remplace temporairement la liste par une chaîne
    if "rep_range" in new_item:
        new_item["rep_range"] = f"__REP_RANGE__{new_item['rep_range'][0]},{new_item['rep_range'][1]}__"

    filtered_data.append(new_item)

# Écriture du JSON
text = json.dumps(filtered_data, indent=4, ensure_ascii=False)

# Remet les listes sans guillemets
text = re.sub(
    r'"__REP_RANGE__(\d+),(\d+)__"',
    r"[\1, \2]",
    text,
)

# Sauvegarde
with OUTPUT_FILE.open("w", encoding="utf-8") as f:
    f.write(text)

print(f"{len(filtered_data)} exercices enregistrés.")