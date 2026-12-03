def add(a, b):
    return a + b


def subtract(a, b):
    return a - b


def multiply(a, b):
    return a * b


def divide(a, b):
    if b == 0:
        return "Cannot divide by zero"
    return a / b


def calculate_material_cost(quantity, price_per_unit):
    return multiply(quantity, price_per_unit)


def main():
    print("Production Material Cost Calculator")

    quantity = 100
    price = 250

    print("Addition:", add(quantity, price))
    print("Subtraction:", subtract(quantity, price))
    print("Multiplication:", multiply(quantity, price))
    print("Division:", divide(quantity, price))

    total_cost = calculate_material_cost(quantity, price)

    print("Total Material Cost:", total_cost)

if __name__ == "__main__":
    main()