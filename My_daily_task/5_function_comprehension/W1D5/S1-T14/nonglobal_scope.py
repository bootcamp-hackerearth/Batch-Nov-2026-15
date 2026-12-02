
def production_department():

    production_status = "Pending"

    def start_production():

        nonlocal production_status

        production_status = "In Progress"

        print("Production Started:", production_status)

    start_production()

    print("Department Status:", production_status)


production_department()