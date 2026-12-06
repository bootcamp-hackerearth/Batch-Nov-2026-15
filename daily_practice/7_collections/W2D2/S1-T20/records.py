# Nested dictionary for fast ID lookup and defaultdict for grouping
from collections import defaultdict

# 1. Nested dict: outer key is lot_id, inner value is a dict of details
lots = {
    "LOT-01": {"item": "STEEL", "qty": 100},
    "LOT-02": {"item": "COPPER", "qty": 50},
}
print("LOT-01 qty:", lots["LOT-01"]["qty"])

# 2. defaultdict(list): creates an empty list automatically for new keys
grouped = defaultdict(list)
grouped["SUP-A"].append("LOT-01")
grouped["SUP-A"].append("LOT-03")
print("Grouped by supplier:", dict(grouped))