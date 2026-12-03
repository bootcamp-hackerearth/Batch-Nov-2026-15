students_a = [101, 102, 103, 104]
students_b = [103, 104, 105, 106]

set_a = set(students_a)
set_b = set(students_b)

print("Union:", set_a | set_b)
print("Intersection:", set_a & set_b)
print("Difference:", set_a - set_b)
print("Symmetric Difference:", set_a ^ set_b)