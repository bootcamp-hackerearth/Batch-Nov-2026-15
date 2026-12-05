# Inheritance: Developer reuses Employee attributes using super()
class Employee:
    def __init__(self, name, emp_id):
        self.name = name
        self.emp_id = emp_id

    def show(self):
        print(f"{self.emp_id}: {self.name}")

class Developer(Employee):
    def __init__(self, name, emp_id, language):
        super().__init__(name, emp_id)   # call parent __init__
        self.language = language

    def code(self):
        print(f"{self.name} writes {self.language}")

dev = Developer("Rajnish", "UST-101", "Python")
dev.show()
dev.code()