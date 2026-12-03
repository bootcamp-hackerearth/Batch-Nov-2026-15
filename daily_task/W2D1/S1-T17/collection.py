import copy


# ---------- Task 1: List operations and copy vs reference ----------
def list_demo():
    print("\n--- List Operations ---")
    nums = [1, 2, 3]
    nums.append(4)
    nums.insert(0, 0)
    nums.remove(2)
    print("After operations:", nums)

    # Reference: both names point to the SAME list
    a = [1, 2, 3]
    b = a
    b.append(99)
    print("Reference ->", a, b)      # both changed

    # Copy: a new, independent list
    c = [1, 2, 3]
    d = c.copy()
    d.append(99)
    print("Copy ->", c, d)           # only d changed

    # Shallow vs deep copy with nested lists
    x = [[1, 2], [3, 4]]
    shallow = x.copy()
    deep = copy.deepcopy(x)
    x[0].append(100)
    print("Shallow ->", shallow)     # inner list changed too
    print("Deep ->", deep)           # unchanged


# ---------- Task 2: Set operations on student IDs ----------
def set_demo():
    print("\n--- Set Operations ---")
    class_a = [101, 102, 103, 104, 102]
    class_b = [103, 104, 105, 106]
    a, b = set(class_a), set(class_b)

    print("Unique in A:", a)
    print("In both classes:", a & b)
    print("All students:", a | b)
    print("Only in A:", a - b)
    print("In A or B, not both:", a ^ b)
    print("Is 101 in A?", 101 in a)


# ---------- Task 3: Inventory manager ----------
inventory = []


def find_by_id(item_id):
    for item in inventory:
        if item["id"] == item_id:
            return item
    return None


def add_item():
    try:
        item_id = int(input("ID: "))
        if find_by_id(item_id):
            print("ID already exists.")
            return
        item = {
            "id": item_id,
            "name": input("Name: "),
            "qty": int(input("Quantity: ")),
            "price": float(input("Price: ")),
        }
    except ValueError:
        print("Invalid number entered.")
        return
    inventory.append(item)
    print("Item added.")


def search_item():
    name = input("Search name: ").lower()
    found = [i for i in inventory if name in i["name"].lower()]
    if found:
        for i in found:
            print(i)
    else:
        print("No item found.")


def update_item():
    try:
        item = find_by_id(int(input("ID to update: ")))
        if not item:
            print("Item not found.")
            return
        item["qty"] = int(input("New quantity: "))
        item["price"] = float(input("New price: "))
        print("Item updated.")
    except ValueError:
        print("Invalid number entered.")


def delete_item():
    try:
        item = find_by_id(int(input("ID to delete: ")))
    except ValueError:
        print("Invalid number entered.")
        return
    if item:
        inventory.remove(item)
        print("Item deleted.")
    else:
        print("Item not found.")


def view_all():
    if not inventory:
        print("Inventory is empty.")
    for i in inventory:
        print(i)


def inventory_manager():
    while True:
        print("\n--- Inventory Manager ---")
        print("1.Add  2.Search  3.Update  4.Delete  5.View  6.Back")
        choice = input("Choose: ")
        if choice == "1":
            add_item()
        elif choice == "2":
            search_item()
        elif choice == "3":
            update_item()
        elif choice == "4":
            delete_item()
        elif choice == "5":
            view_all()
        elif choice == "6":
            break
        else:
            print("Invalid choice.")


# ---------- Main menu ----------
def main():
    while True:
        print("\n===== Main Menu =====")
        print("1. List operations demo")
        print("2. Set operations demo")
        print("3. Inventory manager")
        print("4. Exit")
        choice = input("Choose: ")
        if choice == "1":
            list_demo()
        elif choice == "2":
            set_demo()
        elif choice == "3":
            inventory_manager()
        elif choice == "4":
            print("Goodbye!")
            break
        else:
            print("Invalid choice.")


if __name__ == "__main__":
    main()