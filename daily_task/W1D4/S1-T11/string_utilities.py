def is_palindrome(text):
    """Check whether a string reads the same forward and backward."""
    cleaned_text = text.lower().replace(" ", "")
    return cleaned_text == cleaned_text[::-1]


def count_words(text):
    """Return the number of words in a string."""
    words = text.split()
    return len(words)


def convert_to_title_case(text):
    """Convert the first letter of each word to uppercase."""
    return text.title()



if __name__ == "__main__":

    sample_text = input("Enter a word or sentence: ")

    # Palindrome check
    if is_palindrome(sample_text):
        print("Palindrome: Yes")
    else:
        print("Palindrome: No")

    # Word count
    print(f"Word count: {count_words(sample_text)}")

    # Title case
    print(f"Title case: {convert_to_title_case(sample_text)}")
