from collections import Counter

text = "lot genealogy"

char_count = Counter(text)

print("Character frequency:")
for char, count in char_count.items():
    print(repr(char), ":", count)