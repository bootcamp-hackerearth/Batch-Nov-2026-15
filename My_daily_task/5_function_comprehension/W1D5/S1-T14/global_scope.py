total_lots = 0

def receive_lot():
    
    global total_lots
    total_lots += 1

    print("New lot received")
    print("Total Lots:", total_lots)

def display_lots():

    print("Current Total Lots:", total_lots)

receive_lot()
receive_lot()
receive_lot()

display_lots()