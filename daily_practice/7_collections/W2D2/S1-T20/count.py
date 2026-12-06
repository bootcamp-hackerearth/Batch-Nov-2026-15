# Count status occurrences in one step using collections.Counter
from collections import Counter

statuses = ["available", "hold", "available", "consumed", "available", "hold"]
status_counts = Counter(statuses)   # Counter: automatically counts each item

print("All counts:", dict(status_counts))
print("Most common:", status_counts.most_common(1))