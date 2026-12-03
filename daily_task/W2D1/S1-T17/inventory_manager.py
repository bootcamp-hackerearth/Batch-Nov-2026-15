
"""A simple console-based inventory management system."""

inventory = [
    {"item_id": 101, "name": "Keyboard", "quantity": 25, "price": 750.00},
    {"item_id": 102, "name": "Mouse", "quantity": 40, "price": 450.00},
    {"item_id": 103, "name": "Monitor", "quantity": 15, "price": 8500.00}
]


def display_inventory():
    """Display all available inventory items."""
    if not inventory:
        print("\nInventory is empty.")
        return

    print("\n" + "=" * 65)
    print(f"{'ID':<10}{'NAME':<20}{'QUANTITY':<15}{'PRICE':<15}")
    print("=" * 65)

    for item in inventory:
        print(
            f"{item['item_id']:<10}"
            f"{item['name']:<20}"
            f"{item['quantity']:<15}"
            f"{item['price']:<15.2f}"
        )

    print("=" * 65)


def add_item():
    """Add a new item to the inventory."""
    item_id = int(input("Enter item ID: "))

    for item in inventory:
        if item["item_id"] == item_id:
            print("An item with this ID already exists.")
            return

    name = input("Enter item name: ").strip()
    quantity = int(input("Enter quantity: "))
    price = float(input("Enter price: "))

    if not name or quantity < 0 or price < 0:
        print("Invalid item details.")
        return

    new_item = {
        "item_id": item_id,
        "name": name,
        "quantity": quantity,
        "price": price
    }

    inventory.append(new_item)
    print("Item added successfully.")


def search_item():
    """Search for an inventory item using its ID."""
    item_id = int(input("Enter item ID to search: "))

    for item in inventory:
        if item["item_id"] == item_id:
            print("\nItem found:")
            print(item)
            return

    print("Item not found.")


def update_item():
    """Update the quantity and price of an existing item."""
    item_id = int(input("Enter item ID to update: "))

    for item in inventory:
        if item["item_id"] == item_id:
            print("Current item details:", item)

            quantity = int(input("Enter new quantity: "))
            price = float(input("Enter new price: "))

            if quantity < 0 or price < 0:
                print("Quantity and price cannot be negative.")
                return

            item["quantity"] = quantity
            item["price"] = price

            print("Item updated successfully.")
            return

    print("Item not found.")


def delete_item():
    """Delete an inventory item using its ID."""
    item_id = int(input("Enter item ID to delete: "))

    for item in inventory:
        if item["item_id"] == item_id:
            inventory.remove(item)
            print("Item deleted successfully.")
            return

    print("Item not found.")


def main():
    """Display the menu and process user selections."""
    while True:
        print("\n===== INVENTORY MANAGEMENT SYSTEM =====")
        print("1. Display Inventory")
        print("2. Add Item")
        print("3. Search Item")
        print("4. Update Item")
        print("5. Delete Item")
        print("6. Exit")

        choice = input("Enter your choice (1-6): ")

        if choice == "1":
            display_inventory()
        elif choice == "2":
            add_item()
        elif choice == "3":
            search_item()
        elif choice == "4":
            update_item()
        elif choice == "5":
            delete_item()
        elif choice == "6":
            print("Exiting Inventory Manager. Goodbye!")
            break
        else:
            print("Invalid choice. Please select 1-6.")


if __name__ == "__main__":
    main()
