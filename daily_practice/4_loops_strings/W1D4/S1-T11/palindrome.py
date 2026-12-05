# Check if a word reads the same backward using string slicing
word = input("Enter a word: ").strip().lower()

if word == word[::-1]:        # [::-1] reverses the string
    print(f"'{word}' is a palindrome")
else:
    print(f"'{word}' is not a palindrome")