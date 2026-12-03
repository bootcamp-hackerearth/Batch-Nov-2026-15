# Closure - Multiplier Function

def multiplier(n):

    def multiply(x):
        return n * x

    return multiply


# Testing

double = multiplier(2)
triple = multiplier(3)

print("Double of 5:", double(5))
print("Triple of 5:", triple(5))
print("Double of 10:", double(10))