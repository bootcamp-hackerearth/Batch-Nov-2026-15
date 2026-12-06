# Convert Python dict <-> JSON string using json.dumps and json.loads
import json

payload = {"ship_id": "SHIP-01", "lot_id": "FIN-501", "qty": 20.0}

raw_json = json.dumps(payload)          # dict -> JSON string
print("JSON text:", raw_json)

parsed = json.loads(raw_json)           # JSON string -> dict
print("Parsed lot_id:", parsed["lot_id"])