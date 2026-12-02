# number guessing game using while loop

secret_number = 7
attempts = 0

while True:
    guess = int(input("Enter your guess: "))
    attempts += 1

    if guess == secret_number:
        print("Correct!")
        print(f"You guessed in {attempts} attempts")
        break

    print("Try again")