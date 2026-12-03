import random

#a random number between 1 and 100.
secret_number = random.randint(1, 100)

attempts = 0

print("Number Guessing Game!")
print("I have selected a number between 1 and 100.")

while True:
    guess = int(input("\nEnter your guess: "))

    attempts += 1

    if guess < secret_number:
        print("Too low..Try a higher number.")

    elif guess > secret_number:
        print("Too high...Try a lower number.")

    else:
        print(f"\nCongratulations!!! You guessed the number.")
        print(f"The correct number was {secret_number}.")
        print(f"You guessed it in {attempts} attempts.")
        break
