
from dotenv import load_dotenv
load_dotenv()

from app import create_app


# 1. Development Configuration
dev_app = create_app("development")

print("DEVELOPMENT CONFIGURATION")
print("DEBUG:", dev_app.config["DEBUG"])
print("TESTING:", dev_app.config.get("TESTING", False))
print("SECRET_KEY configured:", bool(dev_app.config["SECRET_KEY"]))


# 2. Testing Configuration
test_app = create_app("testing")

print("\nTEST CONFIGURATION")
print("DEBUG:", test_app.config.get("DEBUG", False))
print("TESTING:", test_app.config["TESTING"])
print("DATABASE_URL:", test_app.config["DATABASE_URL"])


# 3. Production Configuration
prod_app = create_app("production")

print("\nPRODUCTION CONFIGURATION")
print("DEBUG:", prod_app.config["DEBUG"])
print("DATABASE_URL configured:",
      bool(prod_app.config["DATABASE_URL"]))
