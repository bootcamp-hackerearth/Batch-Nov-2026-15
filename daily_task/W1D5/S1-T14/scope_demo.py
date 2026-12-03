company = "UST"

def demo_local_scope():
    """Demonstrate a variable that exists only inside a function."""

    employee = "Faiz"

    print("\n--- Local Scope ---")
    print("Employee:", employee)


def demo_global_scope():
    """Access and modify a global variable."""

    global company

    print("\n--- Global Scope ---")
    print("Company before modification:", company)

    company = "UST Global"

    print("Company after modification:", company)


def demo_nonlocal_scope():
    """Demonstrate access to a variable in an enclosing function."""

    message = "Learning Python"

    def modify_message():
        nonlocal message
        message = "Learning Python Functions and Scope"

    print("\n--- Nonlocal Scope ---")
    print("Before modification:", message)

    modify_message()

    print("After modification:", message)


if __name__ == "__main__":
    demo_local_scope()
    demo_global_scope()
    demo_nonlocal_scope()
