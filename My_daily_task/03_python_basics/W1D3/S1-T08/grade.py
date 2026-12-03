# if - elif - else block

mark = int(input("Enter your mark: "))

if mark >= 90:
    grade = "A"
elif mark >= 75:
    grade = "B"
elif mark >= 50:
    grade = "C"
else:
    grade = "F"

print("Grade:", grade)