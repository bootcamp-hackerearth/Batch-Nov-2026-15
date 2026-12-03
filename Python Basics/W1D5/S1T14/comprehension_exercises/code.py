
# 1. Create a list of numbers from 1 to 20
numbers = [num for num in range(1, 21)]
print("1. Numbers:", numbers)


# 2. Create a list of squares
squares = [num ** 2 for num in range(1, 11)]
print("\n2. Squares:", squares)


# 3. Extract even numbers
even_numbers = [num for num in range(1, 21) if num % 2 == 0]
print("\n3. Even numbers:", even_numbers)


# 4. Convert words to uppercase
words = ["python", "java", "flask", "mysql"]
uppercase_words = [word.upper() for word in words]
print("\n4. Uppercase words:", uppercase_words)


# 5. Extract words with more than 4 characters
words = ["apple", "cat", "banana", "dog", "python"]
long_words = [word for word in words if len(word) > 4]
print("\n5. Words with more than 4 characters:", long_words)


# 6. Create a dictionary of numbers and their squares
square_dict = {num: num ** 2 for num in range(1, 6)}
print("\n6. Square dictionary:", square_dict)


# 7. Create a set of even numbers
even_set = {num for num in range(1, 11) if num % 2 == 0}
print("\n7. Set of even numbers:", even_set)


# 8. Extract vowels from a string
text = "comprehension"
vowels = [char for char in text if char in "aeiou"]
print("\n8. Vowels:", vowels)


# 9. Find the length of each word
words = ["Python", "Flask", "Database", "Project"]
word_lengths = [len(word) for word in words]
print("\n9. Word lengths:", word_lengths)


# 10. Replace negative numbers with zero
numbers = [10, -5, 20, -3, 0, 15]
updated_numbers = [num if num >= 0 else 0 for num in numbers]
print("\n10. Negative numbers replaced with zero:", updated_numbers)
