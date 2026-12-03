from collections import Counter
from pathlib import Path
import re

# Locate the sample text file in the same folder as this script.
file_path = Path(__file__).with_name("sample_text.txt")

# Read the contents of the file.
text = file_path.read_text(encoding="utf-8")

# Convert text to lowercase and extract individual words.
words = re.findall(r"\b[\w']+\b", text.lower())

# Count how many times each word appears.
word_counts = Counter(words)

# Display the total number of words.
print("Total words:", len(words))

# Display the 10 most frequently occurring words.
print("\nTop 10 Most Frequent Words")
print("-" * 30)

for word, count in word_counts.most_common(10):
    print(f"{word:<15} {count}")
