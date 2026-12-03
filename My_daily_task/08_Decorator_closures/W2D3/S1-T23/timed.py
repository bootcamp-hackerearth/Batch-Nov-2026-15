import time


def timed(func):
    def wrapper():
        start = time.time()

        func()

        end = time.time()

        print("Execution time:", end - start, "seconds")

    return wrapper


@timed
def process_lot():
    print("Processing raw material lot...")
    time.sleep(2)
    print("Lot processing completed")


process_lot()