original = [10, 20, 30]

# Reference
ref = original
ref.append(40)

print(original)  # [10, 20, 30, 40]

# Copy
copy_list = original.copy()
copy_list.append(50)

print(original)   # [10, 20, 30, 40]
print(copy_list)  # [10, 20, 30, 40, 50]