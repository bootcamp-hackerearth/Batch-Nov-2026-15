
import json
from typing import Any


# Custom Exceptions
class InsufficientFundsError(Exception):
    pass


class InvalidAmountError(Exception):
    pass


# Bank Account Class
class BankAccount:
    def __init__(self, balance: float = 0.0) -> None:
        self.balance = balance

    def deposit(self, amount: float) -> None:
        if amount <= 0:
            raise InvalidAmountError("Amount must be greater than zero!")

        self.balance += amount
        print("Deposit successful!")

    def withdraw(self, amount: float) -> None:
        if amount <= 0:
            raise InvalidAmountError("Amount must be greater than zero!")

        if amount > self.balance:
            raise InsufficientFundsError("Not enough balance!")

        self.balance -= amount
        print("Withdrawal successful!")

    def show_balance(self) -> None:
        print("Current Balance:", self.balance)


# Save data in JSON file using with
def save_data(account: BankAccount) -> None:
    data = {"balance": account.balance}

    with open("account.json", "w") as file:
        json.dump(data, file, indent=4)


# Load data from JSON file using with
def load_data() -> float:
    try:
        with open("account.json", "r") as file:
            data: dict[str, Any] = json.load(file)

        return float(data["balance"])

    except FileNotFoundError:
        return 0.0


# Main Program
def main() -> None:
    account = BankAccount(load_data())

    while True:
        print("\n--- BANK ACCOUNT ---")
        print("1. Deposit")
        print("2. Withdraw")
        print("3. Check Balance")
        print("4. Exit")

        try:
            choice = int(input("Enter choice: "))

            if choice == 1:
                amount = float(input("Enter deposit amount: "))
                account.deposit(amount)

            elif choice == 2:
                amount = float(input("Enter withdrawal amount: "))
                account.withdraw(amount)

            elif choice == 3:
                account.show_balance()

            elif choice == 4:
                save_data(account)
                print("Data saved. Goodbye!")
                break

            else:
                print("Invalid choice!")

        except ValueError:
            print("Please enter a valid number!")

        except InvalidAmountError as e:
            print("Invalid Amount:", e)

        except InsufficientFundsError as e:
            print("Transaction Failed:", e)

        else:
            print("Operation completed.")

        finally:
            print("Transaction process finished.")


if __name__ == "__main__":
    main()
