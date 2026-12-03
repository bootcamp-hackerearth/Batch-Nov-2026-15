def even_numbers(limit):
    for num in range(2, limit + 1, 2):
        yield num


for number in even_numbers(20):
    print(number, end = " ")