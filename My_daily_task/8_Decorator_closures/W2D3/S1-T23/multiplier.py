def create_multiplier(number):
    def multiply(quantity):
        return number * quantity

    return multiply


double = create_multiplier(2)
triple = create_multiplier(3)

print(double(10))
print(triple(10))