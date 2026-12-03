from collections import namedtuple

Student = namedtuple("Student", ["name", "score"])

students = [
    Student("vetha", 85),
    Student("Yoga", 95),
    Student("Yogesh", 75)
]

leaderboard = sorted(
    students,
    key=lambda student: student.score,
    reverse=True
)

for student in leaderboard:
    print(student.name, "-", student.score)
