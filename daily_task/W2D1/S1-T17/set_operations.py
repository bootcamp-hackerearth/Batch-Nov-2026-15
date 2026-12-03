# Student IDs in two different groups.
group_a = [101, 102, 103, 104, 105, 106]
group_b = [104, 105, 106, 107, 108, 109]

# Convert lists into sets.
students_a = set(group_a)
students_b = set(group_b)

print("Group A:", students_a)
print("Group B:", students_b)

# 1. Union: All unique students from both groups.
all_students = students_a.union(students_b)
print("\nAll students:", all_students)

# 2. Intersection: Students present in both groups.
common_students = students_a.intersection(students_b)
print("Common students:", common_students)

# 3. Difference: Students only in Group A.
only_a = students_a.difference(students_b)
print("Only in Group A:", only_a)

# 4. Difference: Students only in Group B.
only_b = students_b.difference(students_a)
print("Only in Group B:", only_b)

# 5. Symmetric difference: Students in either group, but not both.
unique_students = students_a.symmetric_difference(students_b)
print("Students in exactly one group:", unique_students)

# 6. Membership testing.
student_id = 103
if student_id in students_a:
    print(f"\nStudent {student_id} is present in Group A.")
else:
    print(f"\nStudent {student_id} is not present in Group A.")
