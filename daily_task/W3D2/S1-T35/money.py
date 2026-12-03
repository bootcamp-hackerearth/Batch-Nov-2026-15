class Money:
    def __init__(self, amount):
        self.amount = amount

    def __str__(self):
        return f"₹{self.amount}"

    def __repr__(self):
        return f"Money({self.amount})"

    def __eq__(self, other):
        return self.amount == other.amount

    def __lt__(self, other):
        return self.amount < other.amount


# Create objects
m1 = Money(500)
m2 = Money(200)
m3 = Money(800)

# Display
print(str(m1))
print(repr(m1))

# Compare
print(m1 == m2)
print(m1 < m2)

# Sorting
money_list = [m1, m2, m3]
money_list.sort()

print(money_list)