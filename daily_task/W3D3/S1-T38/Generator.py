
import requests
from itertools import islice


# 1. Generator to yield even numbers
def even_numbers(limit):
    for num in range(2, limit + 1, 2):
        yield num


print("1. EVEN NUMBERS")
for num in even_numbers(20):
    print(num)


# 2. Fibonacci Generator with islice
def fibonacci():
    a, b = 0, 1

    while True:
        yield a
        a, b = b, a + b


print("\n2. FIBONACCI NUMBERS")
for num in islice(fibonacci(), 10):
    print(num)


# 3. Read a large file line by line
def read_file(filename):
    with open(filename, "r") as file:
        for line in file:
            yield line.strip()


print("\n3. READ FILE LINE BY LINE")

# Create sample file
with open("sample.txt", "w") as file:
    file.write("Python\n")
    file.write("Java\n")
    file.write("JavaScript\n")
    file.write("C#\n")

for line in read_file("sample.txt"):
    print(line)


# 4. Call Public JSON API using Requests
print("\n4. PUBLIC JSON API")

url = "https://jsonplaceholder.typicode.com/users"

try:
    response = requests.get(url, timeout=10)
    response.raise_for_status()

    users = response.json()

    for user in users:
        print("Name:", user["name"])
        print("Email:", user["email"])
        print("City:", user["address"]["city"])
        print("------------------")

except requests.exceptions.Timeout:
    print("Request timed out!")

except requests.exceptions.ConnectionError:
    print("Connection error!")

except requests.exceptions.HTTPError as e:
    print("HTTP Error:", e)

except requests.exceptions.RequestException as e:
    print("Request failed:", e)
