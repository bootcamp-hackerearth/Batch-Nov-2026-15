"""W3D4 - S1-T41 (Part 1): Calculator validation with try / except / else / finally."""


def calculate(numerator_input: str, operator: str, denominator_input: str) -> float | None:
    """Safely parse inputs and execute a binary arithmetic operation."""
    result: float | None = None
    try:
        a = float(numerator_input)
        b = float(denominator_input)

        if operator == "+":
            computed = a + b
        elif operator == "-":
            computed = a - b
        elif operator == "*":
            computed = a * b
        elif operator == "/":
            computed = a / b
        else:
            raise ValueError(f"Unsupported operator: {operator!r}")
    except ValueError as exc:
        print(f"[Validation Error] {exc}")
    except ZeroDivisionError:
        print("[Math Error] Cannot divide by zero.")
    else:
        result = round(computed, 4)
        print(f"[Success] {a} {operator} {b} = {result}")
    finally:
        print("[Cleanup] Calculation attempt logged.")

    return result


if __name__ == "__main__":
    calculate("100", "/", "4")
    calculate("100", "/", "0")
    calculate("abc", "+", "5")
    calculate("10", "%", "3")