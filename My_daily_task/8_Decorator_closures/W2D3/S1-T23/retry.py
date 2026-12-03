def retry(max_attempts):
    def decorator(func):
        def wrapper():
            for attempt in range(1, max_attempts + 1):
                try:
                    return func()

                except Exception as error:
                    print("Attempt", attempt, "failed:", error)

            print("All attempts failed")

        return wrapper

    return decorator


count = 0


@retry(max_attempts=3)
def connect_database():
    global count
    count += 1

    if count < 3:
        raise ConnectionError("Database connection failed")

    print("Database connected successfully")


connect_database()