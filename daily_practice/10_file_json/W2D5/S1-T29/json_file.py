# Persist and reload factory lot data using json.dump and json.load
import json
from pathlib import Path

json_file = Path(__file__).with_name("lots_sample.json")
lot_data = {"LOT-001": {"item": "STEEL-01", "qty": 100.0, "status": "available"}}

with open(json_file, "w", encoding="utf-8") as f:
    json.dump(lot_data, f, indent=2)

with open(json_file, "r", encoding="utf-8") as f:
    loaded = json.load(f)

print("Loaded status:", loaded["LOT-001"]["status"])