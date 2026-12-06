# One-line comprehensions for list, dict, and set
nums = [1, 2, 3, 4, 5, 6]

# 1. List comprehension: keep only even numbers and square them
even_squares = [n * n for n in nums if n % 2 == 0]

# 2. Dict comprehension: map each number to its double
double_map = {n: n * 2 for n in nums}

# 3. Set comprehension: unique starting letters
items = ["steel", "sensor", "bolt", "shaft"]
initials = {word[0] for word in items}

print("Even squares (list):", even_squares)
print("Double map (dict):", double_map)
print("Unique initials (set):", initials)