import os

# Set DATABASE_URL in your terminal or .env file.
# Example:
# mysql+pymysql://root:YOUR_PASSWORD@localhost:3306/s2_t26_library
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "mysql+pymysql://root:arun2003@localhost:3306/s2_t26_library"
)
