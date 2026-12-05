# Simple calculator for lot quantities
qty1 = float(input("Enter first lot quantity: "))   # float handles decimals too
qty2 = float(input("Enter second lot quantity: "))
op = input("Choose operation (+, -, *, /): ")

if op == "+":
    print("Total:", qty1 + qty2)
elif op == "-":
    print("Difference:", qty1 - qty2)
elif op == "*":
    print("Multiplied:", qty1 * qty2)
elif op == "/":
    if qty2 != 0:
        print("Divided:", qty1 / qty2)
    else:
        print("Cannot divide by zero")
else:
    print("Invalid operator")