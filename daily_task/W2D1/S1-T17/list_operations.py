items = ["Keyboard", "Mouse", "Monitor", "Headphones"]

print("Original list:", items)

# 1. Adding elements
items.append("Webcam")
print("\nAfter append:", items)

items.insert(1, "USB Cable")
print("After insert:", items)

# 2. Removing elements
items.remove("Mouse")
print("After remove:", items)

removed_item = items.pop()
print("Popped item:", removed_item)
print("After pop:", items)

# 3. Updating an element
items[0] = "Mechanical Keyboard"
print("\nAfter updating first item:", items)

# 4. Sorting and reversing
items.sort()
print("Sorted list:", items)

items.reverse()
print("Reversed list:", items)

# 5. Copy vs reference
original = ["LOT001", "LOT002", "LOT003"]

# A reference points to the same list.
reference = original

# A copy creates a separate list.
copied_list = original.copy()

original.append("LOT004")

print("\n--- Copy vs Reference ---")
print("Original:", original)
print("Reference:", reference)
print("Copied list:", copied_list)
