import random

randomNumber = random.randint(1, 100)

print("Guess the number between 1 and 100")

attempts = 0

while True:
    try:
        num = int(input("Enter the number: "))
        attempts += 1

        if num < 1 or num > 100:
            print("Please enter a number between 1 and 100.")

        elif num < randomNumber:
            print("Too low! Try again.")

        elif num > randomNumber:
            print("Too high! Try again.")

        else:
            print("Congratulations! You guessed correctly.")
            print("Total attempts:", attempts)
            break

    except ValueError:
        print("Please enter a valid number.")