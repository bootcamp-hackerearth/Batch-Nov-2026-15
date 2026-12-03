import json

data = {
    "name": "Vethavarshini",
    "expense": 500
}

with open("data.json", "w") as file:
    json.dump(data, file)

print("Data saved successfully")