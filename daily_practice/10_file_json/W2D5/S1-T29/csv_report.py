# Export and read lot records using csv.DictWriter and csv.DictReader
import csv
from pathlib import Path

csv_file = Path(__file__).with_name("lots_report.csv")
rows = [
    {"lot_id": "LOT-001", "item": "STEEL-01", "qty": 100},
    {"lot_id": "LOT-002", "item": "COPPER-02", "qty": 50},
]

with open(csv_file, "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["lot_id", "item", "qty"])
    writer.writeheader()
    writer.writerows(rows)

with open(csv_file, "r", newline="", encoding="utf-8") as f:
    for row in csv.DictReader(f):
        print(dict(row))