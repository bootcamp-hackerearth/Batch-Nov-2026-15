from collections import Counter

with open("sample.txt", "r") as file:
    text = file.read().lower()

words = text.split()

count = Counter(words)

print("Top 10 Words:")

for word, freq in count.most_common(10):
    print(word, "-", freq)