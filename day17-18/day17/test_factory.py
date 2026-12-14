from api import create_app


class FirstConfig:
    APP_NAME = "First Flask Application"
    TESTING = True


class SecondConfig:
    APP_NAME = "Second Flask Application"
    TESTING = False


# Create two independent Flask applications
app1 = create_app(FirstConfig)
app2 = create_app(SecondConfig)

# Display their configurations
print("Application 1:", app1.config["APP_NAME"])
print("Application 2:", app2.config["APP_NAME"])

# Change the configuration of the first application
app1.config["APP_NAME"] = "Updated First Application"

# Check whether the second application's configuration changed
print("\nAfter updating Application 1:")
print("Application 1:", app1.config["APP_NAME"])
print("Application 2:", app2.config["APP_NAME"])

# Check whether both are separate instances
print("\nAre both applications independent?", app1 is not app2)