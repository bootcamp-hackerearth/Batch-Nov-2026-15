# else runs only when try succeeds; finally runs every single time
def check_ratio(a, b):
    try:
        result = a / b
    except ZeroDivisionError:
        print("Caught division by zero.")
    else:
        print("Division succeeded:", result)
    finally:
        print("Cleanup check completed.\n")

check_ratio(10, 2)
check_ratio(10, 0)