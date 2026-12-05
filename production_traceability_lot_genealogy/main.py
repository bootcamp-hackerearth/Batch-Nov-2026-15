
from storage import load_data, save_data
from lots.lot_management import lot_menu
from production.production_management import production_menu
from serials.serial_management import serial_menu
from shipments.shipment_management import shipment_menu

from trace.traceability import (
    backward_trace,
    forward_trace,
    recall_scope
)

from holds.hold_management import hold_menu

def main():
    data = load_data()

    while True:
        print("\n===== PRODUCTION TRACEABILITY & LOT GENEALOGY =====")
        print("1. Lot Management")
        print("2. Production Management")
        print("3. Serial Management")
        print("4. Shipment Management")
        print("5. Backward Trace")
        print("6. Forward Trace")
        print("7. Recall Scope")
        print("8. Hold / Release Lot")
        print("9. Exit")

        choice = input("\nEnter your choice: ").strip()

        try:
            if choice == "1":
                lot_menu(data)

            elif choice == "2":
                production_menu(data)

            elif choice == "3":
                serial_menu(data)

            elif choice == "4":
                shipment_menu(data)

            elif choice == "5":
                backward_trace(data)

            elif choice == "6":
                forward_trace(data)

            elif choice == "7":
                recall_scope(data)

            elif choice == "8":
                hold_menu(data)

            elif choice == "9":
                print("\nExiting application...")
                break

            else:
                print("Invalid choice! Please select 1-9.")

        except Exception as error:
            print("An unexpected error occurred:", error)

        finally:
            try:
                save_data(data)
            except Exception as error:
                print("Error saving data:", error)

    print("Data saved successfully!")
    print("Thank you for using Production Traceability System.")

if __name__ == "__main__":
    main()