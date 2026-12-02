# Simple number guessing game using a while loop
secret = 7
guess = 0

while guess != secret:
    guess = int(input("Guess the number (1-10): "))
    if guess < secret:
        print("Too low, try again!")
    elif guess > secret:
        print("Too high, try again!")

print("Correct! You guessed it.")