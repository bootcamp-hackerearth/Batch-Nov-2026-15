from collections import Counter

text = "traceability"

# Count the occurrences of each character.
character_count = Counter(text)

print("Original text:", text)
print("\nCharacter frequencies:")

for character, count in character_count.items():
    print(f"{character}: {count}")

# Display the most frequently occurring character.
most_common = character_count.most_common(1)

print("\nMost frequent character:")
print(most_common)