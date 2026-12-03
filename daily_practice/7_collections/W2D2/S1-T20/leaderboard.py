# Sort a dictionary by values to build a simple ranked leaderboard
scores = {"Amith": 88, "Rajnish": 95, "Vetha": 92}

# Sort (name, score) pairs from highest to lowest
ranked = sorted(scores.items(), key=lambda pair: pair[1], reverse=True)

for rank, (name, score) in enumerate(ranked, start=1):
    print(f"{rank}. {name} -> {score}")