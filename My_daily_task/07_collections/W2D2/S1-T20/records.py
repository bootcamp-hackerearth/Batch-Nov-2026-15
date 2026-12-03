from collections import defaultdict

records = [
    ("Raw Material", "LOT001"),
    ("Raw Material", "LOT002"),
    ("Finished Goods", "LOT003")
]

grouped = defaultdict(list)

for category, lot in records:
    grouped[category].append(lot)

print(grouped)