# Catch specific ValueError and ZeroDivisionError instead of crashing
try:
    total = int(input("Enter total units: "))
    boxes = int(input("Enter number of boxes: "))
    per_box = total / boxes
    print("Units per box:", per_box)
except ValueError:
    print("Error: Please enter valid whole numbers only.")
except ZeroDivisionError:
    print("Error: Number of boxes cannot be zero.")