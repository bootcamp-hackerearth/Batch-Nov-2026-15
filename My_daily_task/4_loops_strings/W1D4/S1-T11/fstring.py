count = int(input("How many products? "))

print("\nProduct Price List")
total = 0
for i in range(count):
    name = input("Enter product name: ")
    price = float(input("Enter product price: "))
    total += price
    
    # fstring having a spacing anf float formatting
    print(f"{name:<15} ₹{price:.2f}")
print(f"\nTotal = ",{total})