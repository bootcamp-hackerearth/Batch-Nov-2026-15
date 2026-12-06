# Multiplication table using a for loop and range()
num = int(input("Enter a number: "))

for i in range(1, 11):        # loops from 1 to 10
    print(f"{num} x {i} = {num * i}")