
"""Create multiplier functions using closures."""
def create_multiplier(multiplier):
    """Return a function that multiplies numbers by a given value."""

    def multiply(number):
        return number * multiplier

    return multiply


# Create customized multiplier functions.
double = create_multiplier(2)
triple = create_multiplier(3)
five_times = create_multiplier(5)

# Test the multiplier functions.
print("Double of 10:", double(10))
print("Triple of 10:", triple(10))
print("Five times 10:", five_times(10))
