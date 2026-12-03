inventory = []


def add_item():
    name = input("Item Name: ")
    quantity = int(input("Quantity: "))

    item = {
        "name": name,
        "quantity": quantity
    }

    inventory.append(item)
    print("Item Added")


def search_item():
    name = input("Search Item: ")

    for item in inventory:
        if item["name"] == name:
            print(item)
            return

    print("Item Not Found")


def update_item():
    name = input("Item To Update: ")

    for item in inventory:
        if item["name"] == name:
            item["quantity"] = int(input("New Quantity: "))
            print("Item Updated")
            return

    print("Item Not Found")


def delete_item():
    name = input("Item To Delete: ")

    for item in inventory:
        if item["name"] == name:
            inventory.remove(item)
            print("Item Deleted")
            return

    print("Item Not Found")


while True:
    print("\n1.Add 2.Search 3.Update 4.Delete 5.Exit")

    choice = input("Enter Choice: ")

    if choice == "1":
        add_item()
    elif choice == "2":
        search_item()
    elif choice == "3":
        update_item()
    elif choice == "4":
        delete_item()
    elif choice == "5":
        print("Exiting...")
        break
    else:
        print("Invalid Choice")