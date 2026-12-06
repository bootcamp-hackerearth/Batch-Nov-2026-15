# Tuple: fixed values that cannot be modified accidentally
allowed_states = ("available", "hold", "released", "consumed")

# Tuple packing and unpacking into separate variables
batch_record = ("STEEL-01", 100.5, "kg")
item_name, weight, unit = batch_record

print("First state:", allowed_states[0])
print(f"Unpacked -> Item: {item_name} | Qty: {weight} {unit}")