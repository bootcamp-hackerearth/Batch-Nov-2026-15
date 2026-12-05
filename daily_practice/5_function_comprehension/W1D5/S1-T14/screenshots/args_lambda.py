# *args, **kwargs, lambda, map(), and filter()
def sum_all(*numbers):              # *args packs extra values into a tuple
    return sum(numbers)

def print_details(**info):          # **kwargs packs key=value pairs into a dict
    for key, val in info.items():
        print(f"{key}: {val}")

print("Total:", sum_all(10, 20, 30))
print_details(lot="STEEL-01", status="ready")

# lambda with map() and filter()
nums = [5, 12, 18, 3, 25]
doubled = list(map(lambda n: n * 2, nums))
above_ten = list(filter(lambda n: n > 10, nums))

print("Doubled:", doubled)
print("Above 10:", above_ten)