# EXERCISE 1: Generate squares of numbers from 1 to 10.

squares = [number ** 2 for number in range(1, 11)]
print("1. Squares:", squares)


# EXERCISE 2: Generate even numbers from 1 to 20.

even_numbers = [
    number for number in range(1, 21)
    if number % 2 == 0
]
print("2. Even numbers:", even_numbers)


# EXERCISE 3: Convert a list of names to uppercase.

names = ["faiz", "arun", "rahul", "amal"]

uppercase_names = [name.upper() for name in names]
print("3. Uppercase names:", uppercase_names)


# EXERCISE 4: Extract words longer than 4 characters.

words = ["python", "java", "sql", "javascript", "html"]

long_words = [word for word in words if len(word) > 4]
print("4. Long words:", long_words)


# EXERCISE 5: Calculate the length of each word.

word_lengths = [len(word) for word in words]
print("5. Word lengths:", word_lengths)


# EXERCISE 6: Create a dictionary of numbers and their squares.

square_dictionary = {
    number: number ** 2 for number in range(1, 6)
}
print("6. Square dictionary:", square_dictionary)


# EXERCISE 7: Filter lots that have a quantity greater than 100.

lots = {
    "LOT001": 50,
    "LOT002": 150,
    "LOT003": 250,
    "LOT004": 80
}

large_lots = {
    lot_id: quantity
    for lot_id, quantity in lots.items()
    if quantity > 100
}
print("7. Large lots:", large_lots)


# EXERCISE 8: Create a set of unique characters.

text = "traceability"

unique_characters = {character for character in text}
print("8. Unique characters:", unique_characters)


# EXERCISE 9: Convert Celsius temperatures to Fahrenheit.

celsius = [0, 10, 20, 30, 40]

fahrenheit = [
    (temperature * 9 / 5) + 32
    for temperature in celsius
]
print("9. Fahrenheit:", fahrenheit)


# EXERCISE 10: Filter production orders with good quantity above zero.

production_orders = [
    {"po_id": 101, "qty_good": 100},
    {"po_id": 102, "qty_good": 0},
    {"po_id": 103, "qty_good": 75},
    {"po_id": 104, "qty_good": 0},
    {"po_id": 105, "qty_good": 120}
]

completed_orders = [
    order for order in production_orders
    if order["qty_good"] > 0
]

print("10. Completed production orders:", completed_orders)
