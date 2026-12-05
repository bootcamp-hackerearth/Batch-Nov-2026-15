# Local vs global variable scope
total_count = 0           # global variable (outside all functions)

def add_item():
    global total_count    # lets this function update the global variable
    note = "Added 1"      # local variable (exists only inside add_item)
    total_count += 1
    print(note, "| Total:", total_count)

add_item()
add_item()
print("Final global count:", total_count)