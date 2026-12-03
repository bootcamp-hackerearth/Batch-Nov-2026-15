
def is_palindrome(text):
    text = text.lower()
    return text == text[::-1]


def word_count(sentence):
    return len(sentence.split())


def to_title_case(text):
    return text.title()


print("1. Palindrome Check")
print("2. Word Count")
print("3. Title Case")

choice = input("Choose an option: ")

if choice == "1":
    text = input("Enter a word: ")

    if is_palindrome(text):
        print("Palindrome")
    else:
        print("Not a palindrome")

elif choice == "2":
    text = input("Enter a sentence: ")
    print("Word count:", word_count(text))

elif choice == "3":
    text = input("Enter a sentence: ")
    print("Title Case:", to_title_case(text))

else:
    print("Invalid choice")
