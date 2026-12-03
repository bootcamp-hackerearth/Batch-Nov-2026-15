lots_a = {"LOT001", "LOT002", "LOT003", "LOT004"}

lots_b = {"LOT003", "LOT004", "LOT005", "LOT006"}

print("Order A Lots:", lots_a)
print("Order B Lots:", lots_b)

print("\nAll Lots (Union):")
print(lots_a | lots_b)

print("\nCommon Lots (Intersection):")
print(lots_a & lots_b)

print("\nOnly in Order A:")
print(lots_a - lots_b)

print("\nOnly in Order B:")
print(lots_b - lots_a)