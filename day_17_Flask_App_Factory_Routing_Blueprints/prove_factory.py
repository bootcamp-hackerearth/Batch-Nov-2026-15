
from api import create_app


# # First configuration
# class DevelopmentConfig:
#     TESTING = False
#     APP_NAME = "Development App"
#     DEBUG = True


# # Second configuration
# class TestingConfig:
#     TESTING = True
#     APP_NAME = "Testing App"
#     DEBUG = False


# # Create two independent applications
# app1 = create_app(DevelopmentConfig)
# app2 = create_app(TestingConfig)


# # Display first application configuration
# print("Application 1:")
# print("Name:", app1.config["APP_NAME"])
# print("Testing:", app1.config["TESTING"])
# print("Debug:", app1.config["DEBUG"])


# # Display second application configuration
# print("\nApplication 2:")
# print("Name:", app2.config["APP_NAME"])
# print("Testing:", app2.config["TESTING"])
# print("Debug:", app2.config["DEBUG"])


# # Change Application 1 configuration
# app1.config["APP_NAME"] = "Modified Development App"


# # Verify independence
# print("\nAfter modifying Application 1:")
# print("Application 1:", app1.config["APP_NAME"])
# print("Application 2:", app2.config["APP_NAME"])

environments = ["development", "testing", "production"]

for environment in environments:
    app = create_app(environment)

    print(f"\nEnvironment: {environment}")
    print("DEBUG:", app.config.get("DEBUG", False))
    print("TESTING:", app.config.get("TESTING", False))
    print("DATABASE_URL:", app.config["DATABASE_URL"])
