# ==========================================
# PART 1: EMPLOYEE AND MANAGER
# ==========================================

class Employee:
    def __init__(self, name, base_salary):
        self.name = name
        self.base_salary = base_salary

    def calculate_salary(self):
        return self.base_salary


class Manager(Employee):
    def __init__(self, name, base_salary, team_bonus):
        super().__init__(name, base_salary)
        self.team_bonus = team_bonus

    def calculate_salary(self):
        return self.base_salary + self.team_bonus


# ==========================================
# PART 2: ENGINEER AND INTERN
# ==========================================

class Engineer(Employee):
    def __init__(self, name, base_salary, overtime_hours, hourly_rate):
        super().__init__(name, base_salary)
        self.overtime_hours = overtime_hours
        self.hourly_rate = hourly_rate

    def calculate_salary(self):
        overtime_pay = self.overtime_hours * self.hourly_rate
        return self.base_salary + overtime_pay


class Intern(Employee):
    def __init__(self, name, base_salary, stipend):
        super().__init__(name, base_salary)
        self.stipend = stipend

    def calculate_salary(self):
        return self.stipend


# ==========================================
# PART 3: MIXIN AND CONSULTANT
# ==========================================

class TravelAllowanceMixin:
    def __init__(self, travel_allowance, **kwargs):
        super().__init__(**kwargs)
        self.travel_allowance = travel_allowance

    def calculate_travel_allowance(self):
        return self.travel_allowance


class Consultant(TravelAllowanceMixin, Engineer):
    def __init__(
        self,
        name,
        base_salary,
        overtime_hours,
        hourly_rate,
        travel_allowance
    ):
        super().__init__(
            travel_allowance=travel_allowance,
            name=name,
            base_salary=base_salary,
            overtime_hours=overtime_hours,
            hourly_rate=hourly_rate
        )

    def calculate_salary(self):
        engineer_salary = super().calculate_salary()
        return engineer_salary + self.calculate_travel_allowance()


# ==========================================
# PART 4: PAYROLL FUNCTION
# ==========================================

def process_payroll(employees):

    print("\n========== EMPLOYEE PAYROLL ==========\n")

    total_payroll = 0

    for employee in employees:
        salary = employee.calculate_salary()

        print(f"Employee: {employee.name}")
        print(f"Salary: ₹{salary:,.2f}")
        print("-------------------------------------")

        total_payroll += salary

    print(f"Total Payroll: ₹{total_payroll:,.2f}")


# ==========================================
# MAIN PROGRAM
# ==========================================

if __name__ == "__main__":

    employees = [
        Employee("Arun", 30000),

        Manager("Priya", 50000, 10000),

        Engineer("Rahul", 40000, 10, 500),

        Intern("Kiran", 8000, 8000),

        Consultant("Amith", 60000, 5, 1000, 5000)
    ]

    # Display Method Resolution Order
    print("Consultant MRO:")
    print(Consultant.__mro__)

    # Process payroll
    process_payroll(employees)