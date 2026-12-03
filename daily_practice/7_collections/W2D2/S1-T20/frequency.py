# Count word frequency from sample.txt using a dict and .get()
from pathlib import Path

# Read sample.txt sitting in the same folder as this script
text = Path(__file__).with_name("sample.txt").read_text().lower().split()
counts = {}                      # dict: stores {word: count}

for word in text:
    counts[word] = counts.get(word, 0) + 1   # .get() avoids KeyError on new words

print("Word frequencies:", counts)