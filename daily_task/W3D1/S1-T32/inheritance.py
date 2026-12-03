
class Employee:
    """Base class representing a generic employee."""

    def __init__(self, emp_id: str, name: str, base_salary: float) -> None:
        self.emp_id = emp_id
        self.name = name
        self.base_salary = base_salary

    def calculate_pay(self) -> float:
        """Return base monthly pay."""
        return self.base_salary

    def __str__(self) -> str:
        return f"{self.__class__.__name__}({self.emp_id}: {self.name})"


class Manager(Employee):
    """Manager subclass extending Employee with a performance bonus."""

    def __init__(
        self, emp_id: str, name: str, base_salary: float, bonus: float, department: str
    ) -> None:
        super().__init__(emp_id, name, base_salary)
        self.bonus = bonus
        self.department = department

    def calculate_pay(self) -> float:
        return super().calculate_pay() + self.bonus


class Engineer(Employee):
    """Engineer subclass overriding salary calculation with overtime hours."""

    def __init__(
        self,
        emp_id: str,
        name: str,
        base_salary: float,
        overtime_hours: float = 0.0,
        overtime_rate: float = 500.0,
    ) -> None:
        super().__init__(emp_id, name, base_salary)
        self.overtime_hours = overtime_hours
        self.overtime_rate = overtime_rate

    def calculate_pay(self) -> float:
        return self.base_salary + (self.overtime_hours * self.overtime_rate)


class Intern(Employee):
    """Intern subclass overriding salary calculation with a fixed stipend."""

    def __init__(self, emp_id: str, name: str, stipend: float, duration_months: int) -> None:
        super().__init__(emp_id, name, base_salary=stipend)
        self.duration_months = duration_months

    def calculate_pay(self) -> float:
        # Interns receive their fixed stipend without variable components
        return self.base_salary


class ContractorMixin:
    """Mixin providing external contract metadata and retainer allowance."""

    def __init__(self, agency_name: str, retainer_allowance: float = 0.0, **kwargs) -> None:
        super().__init__(**kwargs)
        self.agency_name = agency_name
        self.retainer_allowance = retainer_allowance

    def contract_summary(self) -> str:
        return f"Contracted via {self.agency_name} (Retainer: {self.retainer_allowance:,.2f})"


class Consultant(Engineer, ContractorMixin):
    """Consultant inheriting from both Engineer and ContractorMixin."""

    def __init__(
        self,
        emp_id: str,
        name: str,
        base_salary: float,
        agency_name: str,
        retainer_allowance: float = 0.0,
        overtime_hours: float = 0.0,
        overtime_rate: float = 650.0,
    ) -> None:
        # Initialize Engineer (which calls Employee.__init__) and ContractorMixin explicitly
        Engineer.__init__(self, emp_id, name, base_salary, overtime_hours, overtime_rate)
        ContractorMixin.__init__(self, agency_name=agency_name, retainer_allowance=retainer_allowance)

    def calculate_pay(self) -> float:
        return super().calculate_pay() + self.retainer_allowance


def process_payroll(employees: list[Employee]) -> float:
    """Polymorphic payroll processor that works on any Employee subclass."""
    total_payout = 0.0
    print("--- Monthly Payroll Summary ---")
    for emp in employees:
        pay = emp.calculate_pay()
        total_payout += pay
        print(f"{emp:<32} | Net Pay: {pay:>10,.2f}")
    print("-" * 52)
    print(f"{'Total Payroll':<32} |          {total_payout:>10,.2f}")
    return total_payout


if __name__ == "__main__":
    # 1. Inspect Method Resolution Order (MRO) for Consultant
    print("Consultant MRO:")
    for cls in Consultant.__mro__:
        print(" ->", cls.__name__)
    print()

    # 2. Instantiate diverse Employee types
    mgr = Manager("E-101", "Arjun Nair", base_salary=95000.0, bonus=15000.0, department="Shop Floor")
    eng = Engineer("E-102", "Meera Krishnan", base_salary=70000.0, overtime_hours=10, overtime_rate=600.0)
    intern = Intern("E-103", "Rahul Menon", stipend=18000.0, duration_months=6)
    consultant = Consultant(
        "C-201",
        "Divya Varma",
        base_salary=85000.0,
        agency_name="UST Engineering Partners",
        retainer_allowance=10000.0,
        overtime_hours=8,
    )

    print(consultant.contract_summary())
    print()

    # 3. Run polymorphic payroll function
    staff: list[Employee] = [mgr, eng, intern, consultant]
    total = process_payroll(staff)

    # 4. Verification assertions
    assert mgr.calculate_pay() == 110000.0
    assert eng.calculate_pay() == 76000.0
    assert intern.calculate_pay() == 18000.0
    assert consultant.calculate_pay() == 100200.0
    assert total == 304200.0
    print("\nAll assertions passed successfully!")