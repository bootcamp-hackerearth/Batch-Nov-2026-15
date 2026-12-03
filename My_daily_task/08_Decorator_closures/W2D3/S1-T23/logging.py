def logging_decorator(func):
    def wrapper():
        print("Production activity started")
        func()
        print("Production activity completed")

    return wrapper


@logging_decorator
def create_production_order():
    print("Production order created successfully")

# calling 
create_production_order()