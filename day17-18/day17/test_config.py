from api import create_app


# Development configuration
dev_app = create_app()

print("Development DEBUG:", dev_app.config["DEBUG"])
print("Development SECRET_KEY:", dev_app.config["SECRET_KEY"])


# Testing configuration
test_app = create_app("config.TestConfig")

print("\nTesting mode:", test_app.config["TESTING"])
print("Testing DEBUG:", test_app.config["DEBUG"])
print("Testing DATABASE_URL:", test_app.config["DATABASE_URL"])


# Production configuration
prod_app = create_app("config.ProductionConfig")

print("\nProduction DEBUG:", prod_app.config["DEBUG"])
print("Production DATABASE_URL:", prod_app.config["DATABASE_URL"])


# Reflection:
# Development uses os.environ.get() because it provides a safe default value.
# Production uses os.environ[] because DATABASE_URL must be configured.
# If the production environment variable is missing, the application should fail immediately.