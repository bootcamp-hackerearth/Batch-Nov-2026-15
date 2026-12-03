import requests

url = "https://jsonplaceholder.typicode.com/users"

try:
    response = requests.get(url, timeout=10)

    response.raise_for_status()

    users = response.json()

    for user in users:
        print("Name:", user["name"])
        print("Email:", user["email"])
        print("City:", user["address"]["city"])
        print("-------------------")

except requests.exceptions.RequestException as error:
    print("API Error:", error)

except ValueError:
    print("Invalid JSON response")