# Count total words and characters in a sentence
text = input("Enter text: ").strip()
words = text.split()          # splits text by spaces into a list

print("Total words:", len(words))
print("Characters (no spaces):", len(text.replace(" ", "")))