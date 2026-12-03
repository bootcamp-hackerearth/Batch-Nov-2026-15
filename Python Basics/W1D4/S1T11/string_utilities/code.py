
# Palindrome Check
word = input("Enter a word: ")

if word.lower() == word[::-1].lower():
    print("Palindrome")
else:
    print("Not a palindrome")


# Word Count
sentence = input("\nEnter a sentence: ")
words = sentence.split()

print("Word count:", len(words))


# Title Case
text = input("\nEnter a sentence: ")
print("Title case:", text.title())
