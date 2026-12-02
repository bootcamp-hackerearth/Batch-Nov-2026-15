
# Grade Classifier

print(" GRADE CLASSIFIER ")

marks = float(input("Enter your marks (0-100): "))

if marks < 0 or marks > 100:
    print("Invalid marks! Enter a value between 0 and 100.")

elif marks >= 90:
    print("Grade: A")
    print("Performance: Excellent")

elif marks >= 80:
    print("Grade: B")
    print("Performance: Very Good")

elif marks >= 70:
    print("Grade: C")
    print("Performance: Good")

elif marks >= 60:
    print("Grade: D")
    print("Performance: Average")

else:
    print("Grade: F")
    print("Performance: Failed")
