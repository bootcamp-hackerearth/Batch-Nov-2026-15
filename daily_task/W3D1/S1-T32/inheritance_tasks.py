"""
Inheritance & Method Overriding Tasks (single file)
1. Employee and Manager using super().__init__
2. Override salary calculation in Engineer and Intern
3. Consultant inherits from Engineer and a mixin; print __mro__
4. Payroll function that works on any Employee
"""


# ---------- Task 1: Employee and Manager ----------
class Employee:
    def __init__(self, name, base_salary):
        self.name = name
        self.base_salary = base_salary

    def calculate_salary(self):
        return self.base_salary

    def __str__(self):
        return f"{self.__class__.__name__}({self.name})"


class Manager(Employee):
    def __init__(self, name, base_salary, team_size):
        super().__init__(name, base_salary)      # set up the parent part
        self.team_size = team_size

    def calculate_salary(self):
        # base salary + 1000 for each team member
        return self.base_salary + 1000 * self.team_size


# ---------- Task 2: Engineer and Intern override salary ----------
class Engineer(Employee):
    def __init__(self, name, base_salary, projects):
        super().__init__(name, base_salary)
        self.projects = projects

    def calculate_salary(self):
        # base salary + 2000 per project
        return self.base_salary + 2000 * self.projects


class Intern(Employee):
    def calculate_salary(self):
        # interns get 50% of base salary
        return self.base_salary * 0.5


# ---------- Task 3: Mixin and Consultant ----------
class ReportMixin:
    """Adds a report() method to any class that has name and calculate_salary()."""

    def report(self):
        return f"Report: {self.name} earns {self.calculate_salary():,.2f}"


class Consultant(Engineer, ReportMixin):
    def __init__(self, name, hourly_rate, hours, projects=0):
        super().__init__(name, base_salary=0, projects=projects)
        self.hourly_rate = hourly_rate
        self.hours = hours

    def calculate_salary(self):
        # paid per hour, plus the Engineer project bonus
        return self.hourly_rate * self.hours + super().calculate_salary()


# ---------- Task 4: Payroll function ----------
def payroll(employees):
    """Works on any Employee (or child) because each one has calculate_salary()."""
    total = 0
    print(f"{'Name':<10}{'Role':<12}{'Salary':>12}")
    print("-" * 34)
    for emp in employees:
        salary = emp.calculate_salary()      # polymorphism in action
        total += salary
        print(f"{emp.name:<10}{emp.__class__.__name__:<12}{salary:>12,.2f}")
    print("-" * 34)
    print(f"{'Total':<22}{total:>12,.2f}")
    return total


def main():
    staff = [
        Employee("Asha", 30000),
        Manager("Ravi", 60000, team_size=5),
        Engineer("Anu", 50000, projects=3),
        Intern("Sam", 20000),
        Consultant("Meera", hourly_rate=100, hours=120, projects=1),
    ]

    print("=== Payroll ===")
    total = payroll(staff)

    print("\n=== Mixin report ===")
    print(staff[-1].report())

    print("\n=== MRO of Consultant ===")
    print(Consultant.__mro__)
    print([cls.__name__ for cls in Consultant.__mro__])

    print("\n=== Quick checks ===")
    assert staff[0].calculate_salary() == 30000
    assert staff[1].calculate_salary() == 65000
    assert staff[2].calculate_salary() == 56000
    assert staff[3].calculate_salary() == 10000
    assert staff[4].calculate_salary() == 14000
    assert total == 175000
    assert isinstance(staff[4], Engineer) and isinstance(staff[4], Employee)
    assert issubclass(Consultant, ReportMixin)
    print("All checks passed!")


if __name__ == "__main__":
    main()
