
products = [
    ("Laptop", 55000),
    ("Mouse", 500),
    ("Keyboard", 1200),
    ("Monitor", 15000)
]

print(f"{'Product':<15} {'Price':>10}")
print("-" * 26)

for name, price in products:
    print(f"{name:<15} {price:>10.2f}")
