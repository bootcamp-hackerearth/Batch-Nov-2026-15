
secret_number = 25
attempts = 0

while True:
    guess = int(input("Guess the number: "))
    attempts += 1

    if guess == secret_number:
        print("Correct guess!")
        print("Total attempts:", attempts)
        break

    elif guess < secret_number:
        print("Too low! Try again.")

    else:
        print("Too high! Try again.")
