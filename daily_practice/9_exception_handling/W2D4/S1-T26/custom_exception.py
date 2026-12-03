# Custom exception class inheriting from Exception
class StockLimitError(Exception):
    def __init__(self, message, code=422):
        super().__init__(message)
        self.code = code

def withdraw(stock, amount):
    if amount > stock:
        raise StockLimitError("Requested amount exceeds available stock", 422)
    return stock - amount

try:
    withdraw(10, 15)
except StockLimitError as err:
    print(f"Custom Error ({err.code}): {err}")