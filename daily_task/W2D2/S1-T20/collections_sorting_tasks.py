"""
Collections Module & Sorting Tasks (single file)
1. Count characters with Counter
2. Group records with defaultdict(list)
3. Word-frequency counter for a text file (top 10 words)
4. Leaderboard using namedtuple and sorted()
"""
import os
import re
from collections import Counter, defaultdict, namedtuple


# ---------- Task 1: Count characters with Counter ----------
def char_count_demo():
    print("\n--- Character Count ---")
    text = input("Enter text: ") or "hello world"
    # count letters only, ignore spaces and case
    chars = [c for c in text.lower() if c.isalpha()]
    count = Counter(chars)
    print("All counts:", dict(count))
    print("Top 3:", count.most_common(3))


# ---------- Task 2: Group records with defaultdict(list) ----------
def group_records_demo():
    print("\n--- Group Records by Department ---")
    employees = [
        {"name": "Ravi", "dept": "IT"},
        {"name": "Anu", "dept": "HR"},
        {"name": "Sam", "dept": "IT"},
        {"name": "Meera", "dept": "Finance"},
        {"name": "John", "dept": "HR"},
    ]
    groups = defaultdict(list)
    for emp in employees:
        groups[emp["dept"]].append(emp["name"])

    for dept, names in groups.items():
        print(f"{dept}: {', '.join(names)}")


# ---------- Task 3: Word-frequency counter for a text file ----------
def word_frequency_demo():
    print("\n--- Word Frequency (Top 10) ---")
    filename = input("Text file name (press Enter for sample.txt): ") or "sample.txt"

    # create a sample file if it does not exist
    if filename == "sample.txt" and not os.path.exists(filename):
        with open(filename, "w", encoding="utf-8") as f:
            f.write(
                "Python is easy. Python is powerful. Learning Python is fun "
                "and Python helps you build things. The best way to learn is "
                "to practice, and practice makes the learning easy."
            )
        print("Created sample.txt for you.")

    try:
        with open(filename, "r", encoding="utf-8") as f:
            text = f.read().lower()
    except FileNotFoundError:
        print("File not found.")
        return

    words = re.findall(r"[a-z']+", text)     # only words, no punctuation
    count = Counter(words)

    print(f"Total words: {len(words)} | Unique words: {len(count)}")
    print("Top 10 words:")
    for rank, (word, freq) in enumerate(count.most_common(10), start=1):
        print(f"{rank:>2}. {word:<12} {freq}")


# ---------- Task 4: Leaderboard using namedtuple and sorted() ----------
Player = namedtuple("Player", ["name", "score", "level"])


def leaderboard_demo():
    print("\n--- Leaderboard ---")
    players = [
        Player("Ravi", 850, 5),
        Player("Anu", 920, 6),
        Player("Sam", 850, 4),
        Player("Meera", 700, 3),
        Player("John", 920, 7),
    ]

    # score high to low; ties broken by name A to Z
    ranked = sorted(players, key=lambda p: (-p.score, p.name))

    print(f"{'Rank':<6}{'Name':<10}{'Score':<8}{'Level'}")
    for rank, p in enumerate(ranked, start=1):
        print(f"{rank:<6}{p.name:<10}{p.score:<8}{p.level}")


# ---------- Main menu ----------
def main():
    while True:
        print("\n===== Main Menu =====")
        print("1. Character count (Counter)")
        print("2. Group records (defaultdict)")
        print("3. Word frequency (top 10)")
        print("4. Leaderboard (namedtuple + sorted)")
        print("5. Exit")
        choice = input("Choose: ")
        if choice == "1":
            char_count_demo()
        elif choice == "2":
            group_records_demo()
        elif choice == "3":
            word_frequency_demo()
        elif choice == "4":
            leaderboard_demo()
        elif choice == "5":
            print("Goodbye!")
            break
        else:
            print("Invalid choice.")


if __name__ == "__main__":
    main()