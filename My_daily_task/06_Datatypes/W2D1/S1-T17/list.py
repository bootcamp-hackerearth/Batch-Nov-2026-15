lots = ["LOT001", "LOT002", "LOT003"]

print("Original Lots:", lots)

lots.append("LOT004")
print("After Adding Lot:", lots)

lots.remove("LOT002")
print("After Removing Lot:", lots)

lots.insert(1, "LOT005")
print("After Inserting Lot:", lots)

print("First Lot:", lots[0])


# reference

production_lots = ["LOT001", "LOT002"]

lots_ref = production_lots
lots_ref.append("LOT003")

print("Production Lots:", production_lots)
print("Reference Lots:", lots_ref)


# copy

lots_copy = production_lots.copy()
lots_copy.append("LOT004")

print("Production Lots:", production_lots)
print("Copied Lots:", lots_copy)
