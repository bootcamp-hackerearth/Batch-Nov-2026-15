# Retry Decorator

from functools import wraps

def retry(max_attempts):

    def decorator(func):

        @wraps(func)
        def wrapper(*args, **kwargs):

            for attempt in range(1, max_attempts + 1):

                try:

                    print(f"Attempt {attempt}")

                    result = func(*args, **kwargs)

                    return result

                except Exception as e:

                    print(f"Attempt {attempt} failed: {e}")

                    if attempt == max_attempts:
                        print("All attempts failed.")
                        raise

        return wrapper

    return decorator


# Testing

attempt_count = 0


@retry(max_attempts=3)
def connect_database():

    global attempt_count

    attempt_count += 1

    if attempt_count < 3:
        raise ConnectionError("Database unavailable")

    return "Database connected successfully!"


try:

    result = connect_database()

    print(result)

except Exception as e:

    print("Final error:", e)