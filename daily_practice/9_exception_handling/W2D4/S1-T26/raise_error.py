# Raise ValueError immediately when a quantity rule is broken
def set_batch_qty(qty):
    if qty <= 0:
        raise ValueError("Batch quantity must be greater than zero")
    return qty

try:
    print("Valid qty:", set_batch_qty(25))
    print("Invalid qty:", set_batch_qty(-5))
except ValueError as err:
    print("Validation failed:", err)