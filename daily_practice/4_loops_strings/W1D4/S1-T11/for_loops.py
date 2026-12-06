# 1. Basic for loop with range()
for num in range(1, 6):       # prints 1 to 5
    print("Count:", num)

# 2. enumerate() gives index number and value together
boxes = ["BOX-A", "BOX-B", "BOX-C"]
for index, box in enumerate(boxes, start=1):
    print(f"{index}. {box}")

# 3. zip() pairs two lists side by side
weights = [10, 25, 40]
for box, kg in zip(boxes, weights):
    print(f"{box} -> {kg} kg")