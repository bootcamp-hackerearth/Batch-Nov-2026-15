from collections import Counter
import re
from pathlib import Path

file_path = Path(__file__).parent / "sample.txt"

with open(file_path, "r") as file:
    text = file.read().lower()

words = re.findall(r"\b\w+\b", text)

word_count = Counter(words)

print(word_count.most_common(10))