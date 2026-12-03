products = [
    ("Keyboard", 2, 750.00),
    ("Mouse", 3, 450.00),
    ("Monitor", 1, 8500.00),
    ("USB Cable", 5, 120.00),
    ("Headphones", 2, 1500.00)
]


print("=" * 65)
print(f"{'PRODUCT':<20}{'QUANTITY':>10}{'UNIT PRICE':>15}{'TOTAL':>15}")
print("=" * 65)

grand_total = 0

for name, quantity, price in products:
    total = quantity * price
    grand_total += total

    print(f"{name:<20}{quantity:>10}{price:>15.2f}{total:>15.2f}")


print("=" * 65)
print(f"{'GRAND TOTAL':<45}{grand_total:>20.2f}")
print("=" * 65)
