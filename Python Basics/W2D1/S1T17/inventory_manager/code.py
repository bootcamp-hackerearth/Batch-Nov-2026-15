
inventory = []


# 1. Add Item
def add_item():
    item_id = int(input("Enter Item ID: "))

    # Check for duplicate ID
    for item in inventory:
        if item["item_id"] == item_id:
            print("Item ID already exists!")
            return

    name = input("Enter Item Name: ")
    quantity = int(input("Enter Quantity: "))
    price = float(input("Enter Price: "))

    item = {
        "item_id": item_id,
        "name": name,
        "quantity": quantity,
        "price": price
    }

    inventory.append(item)
    print("Item added successfully!")


# 2. Search Item
def search_item():
    item_id = int(input("Enter Item ID to search: "))

    for item in inventory:
        if item["item_id"] == item_id:
            print("\nItem Found!")
            print(item)
            return

    print("Item not found!")


# 3. Update Item
def update_item():
    item_id = int(input("Enter Item ID to update: "))

    for item in inventory:
        if item["item_id"] == item_id:
            print("1. Update Name")
            print("2. Update Quantity")
            print("3. Update Price")

            choice = input("Enter your choice: ")

            if choice == "1":
                item["name"] = input("Enter new name: ")

            elif choice == "2":
                item["quantity"] = int(input("Enter new quantity: "))

            elif choice == "3":
                item["price"] = float(input("Enter new price: "))

            else:
                print("Invalid choice!")
                return

            print("Item updated successfully!")
            return

    print("Item not found!")


# 4. Delete Item
def delete_item():
    item_id = int(input("Enter Item ID to delete: "))

    for item in inventory:
        if item["item_id"] == item_id:
            inventory.remove(item)
            print("Item deleted successfully!")
            return

    print("Item not found!")


# 5. Display All Items
def display_items():
    if not inventory:
        print("Inventory is empty!")
        return

    print("\n--- INVENTORY DETAILS ---")

    for item in inventory:
        print("-------------------------")
        print("Item ID:", item["item_id"])
        print("Name:", item["name"])
        print("Quantity:", item["quantity"])
        print("Price:", item["price"])


# Main Menu
def main():
    while True:
        print("\n===== INVENTORY MANAGER =====")
        print("1. Add Item")
        print("2. Search Item")
        print("3. Update Item")
        print("4. Delete Item")
        print("5. Display Items")
        print("6. Exit")

        choice = input("Enter your choice: ")

        if choice == "1":
            add_item()

        elif choice == "2":
            search_item()

        elif choice == "3":
            update_item()

        elif choice == "4":
            delete_item()

        elif choice == "5":
            display_items()

        elif choice == "6":
            print("Exiting Inventory Manager...")
            break

        else:
            print("Invalid choice! Try again.")


# Program Execution
main()
