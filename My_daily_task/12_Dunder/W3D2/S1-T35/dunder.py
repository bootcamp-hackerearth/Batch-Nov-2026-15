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


m1 = Money(100)
m2 = Money(200)
m3 = Money(100)

print(m1)
print(repr(m1))

print(m1 == m3)
print(m1 < m2)

money_list = [m2, m1, m3]
print(sorted(money_list))