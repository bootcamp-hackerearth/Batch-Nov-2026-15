from collections import defaultdict

employees = [
    ("Amith", "IT"),
    ("Rahul", "HR"),
    ("Arun", "IT"),
    ("Priya", "Finance"),
    ("Kiran", "HR")
]

departments = defaultdict(list)

for name, department in employees:
    departments[department].append(name)

for department, names in departments.items():
    print(department, ":", names)