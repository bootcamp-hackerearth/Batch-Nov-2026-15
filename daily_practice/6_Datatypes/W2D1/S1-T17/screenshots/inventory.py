# Mini stock check combining list, tuple, and set
batch_weights = [40.0, 35.5, 24.5]           # list of box weights
suppliers = ["SUP-A", "SUP-B", "SUP-A"]      # list with duplicate supplier
limits = (10.0, 200.0)                       # tuple: (min_qty, max_qty)

total_weight = sum(batch_weights)
unique_suppliers = set(suppliers)            # convert list to set for unique count

print("Total Weight:", total_weight, "kg")
print("Unique Suppliers:", unique_suppliers)
print("Within limits?", limits[0] <= total_weight <= limits[1])