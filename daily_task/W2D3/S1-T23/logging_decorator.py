
"""Demonstrate a reusable logging decorator."""
from functools import wraps

def log_execution(func):
    """Log the start and completion of a function."""

    @wraps(func)
    def wrapper(*args, **kwargs):
        print(f"[LOG] Starting: {func.__name__}")

        result = func(*args, **kwargs)

        print(f"[LOG] Completed: {func.__name__}")

        return result

    return wrapper


@log_execution
def process_production_order(po_id):
    """Simulate processing a production order."""

    print(f"Processing production order: {po_id}")
    return f"Production order {po_id} processed successfully"


@log_execution
def calculate_production_cost(quantity, unit_cost):
    """Calculate the total production cost."""

    return quantity * unit_cost


# Test the first decorated function.
print("\n--- Production Order ---")
message = process_production_order(101)
print("Result:", message)

# Test the second decorated function.
print("\n--- Production Cost ---")
cost = calculate_production_cost(50, 250)
print("Total cost:", cost)
