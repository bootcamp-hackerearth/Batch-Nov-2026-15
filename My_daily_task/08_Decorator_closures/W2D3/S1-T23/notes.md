### Closures
- Created a closure using an outer function and an inner function.
- The inner function remembers the multiplier value from the outer function.
- Example: Created `double` and `triple` functions to multiply production quantities.

![alt text](screenshots/multi.png)

### Logging Decorator
- Created a decorator using an inner wrapper function.
- Displays a message before and after the original function executes.
- Example: Tracks when a production order starts and completes.

![alt text](screenshots/logging.png)

### Timed Decorator (@timed)
- Used the `time` module to measure function execution time.
- Recorded the start time and end time.
- Example: Measured the time taken for lot processing using `time.sleep()`.

![alt text](screenshots/timed.png)

### Retry Decorator (@retry)
- Created a decorator that accepts `max_attempts` as an argument.
- Used `try` and `except` to handle failures.
- Repeats function execution until it succeeds or reaches the maximum attempts.
- Example: Simulated database connection failures and retried up to 3 attempts.

![alt text](screenshots/retry.png)