class Employee:
    def __init__(self, name, salary):
        self.name = name
        self.salary = salary

    def calculate_salary(self):
        return self.salary


class Manager(Employee):
    def __init__(self, name, salary, bonus):
        super().__init__(name, salary)
        self.bonus = bonus

    def calculate_salary(self):
        return self.salary + self.bonus


class Engineer(Employee):
    def calculate_salary(self):
        return self.salary + 5000


class Intern(Employee):
    def calculate_salary(self):
        return self.salary - 1000


# Mixin
class ReportMixin:
    def report(self):
        print(f"{self.name} submitted report")


class Consultant(Engineer, ReportMixin):
    pass


# Payroll function
def payroll(emp):
    print(f"{emp.name}: ₹{emp.calculate_salary()}")


m = Manager("Vetha", 50000, 10000)
e = Engineer("Yoga", 40000)
i = Intern("Yogesh", 15000)
c = Consultant("Deva", 45000)

payroll(m)
payroll(e)
payroll(i)
payroll(c)

c.report()

print("\nMRO:")
for cls in Consultant.__mro__:
    print(cls.__name__)