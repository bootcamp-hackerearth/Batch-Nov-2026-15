
from collections import defaultdict

production_records = [
    {"po_id": 101, "item_id": 201, "status": "COMPLETED"},
    {"po_id": 102, "item_id": 202, "status": "IN_PROGRESS"},
    {"po_id": 103, "item_id": 201, "status": "COMPLETED"},
    {"po_id": 104, "item_id": 203, "status": "ON_HOLD"},
    {"po_id": 105, "item_id": 202, "status": "COMPLETED"},
]

# Create a dictionary where each new key gets an empty list.
records_by_status = defaultdict(list)

# Group records according to their status.
for record in production_records:
    records_by_status[record["status"]].append(record)

# Display the grouped records.
print("Production Records Grouped by Status")

for status, records in records_by_status.items():
    print(f"\n{status}:")
    for record in records:
        print(
            f"  PO ID: {record['po_id']}, "
            f"Item ID: {record['item_id']}"
        )

# Convert defaultdict into a regular dictionary.
regular_dictionary = dict(records_by_status)

print("\nDictionary type:", type(regular_dictionary).__name__)
