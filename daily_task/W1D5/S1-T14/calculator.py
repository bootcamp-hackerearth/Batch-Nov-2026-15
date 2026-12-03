
def add(a, b):
    """Return the sum of two numbers."""
    return a + b


def subtract(a, b):
    """Return the difference between two numbers."""
    return a - b


def multiply(a, b):
    """Return the product of two numbers."""
    return a * b


def divide(a, b):
    """Divide two numbers and handle division by zero."""
    if b == 0:
        return "Cannot divide by zero"
    return a / b


def calculator():
    """Run the calculator application."""

    num1 = float(input("Enter first number: "))
    operator = input("Enter operator (+, -, *, /): ")
    num2 = float(input("Enter second number: "))
    
    match operator :
        case "+":
            result = add(num1, num2)

        case "-":
            result = subtract(num1, num2)

        case "*":
            result = multiply(num1, num2)

        case "/":
            result = divide(num1, num2)

        case _:
            result = "Invalid operator"

    print("Result:", result)


calculator()
