# Basic Python data types using simple factory names
lot_name = "STEEL-01"     # str: text name
lot_count = 5             # int: whole number
weight_kg = 45.5          # float: decimal number
is_ready = True           # bool: True or False
note = None               # None: empty value for now

# Type casting: converting text "10" into an integer
extra_lots = int("10")
total_lots = lot_count + extra_lots

print(f"Lot: {lot_name} | Total Lots: {total_lots} | Weight: {weight_kg} kg")
print("Ready?", is_ready, "| Note:", note)