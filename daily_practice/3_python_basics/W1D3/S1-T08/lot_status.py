# Simple status check using if-elif-else and 'in' operator
lot_name = "COPPER-02"
qty = 25
status = "available"  # options: available, hold, empty

valid_status = ("available", "hold", "empty")  # tuple of allowed states



if status not in valid_status:
    print("Unknown status")
elif status == "hold":
    print(f"{lot_name} is paused on hold.")
elif qty == 0:
    print(f"{lot_name} is empty.")
else:
    print(f"{lot_name} is ready ({qty} units).")