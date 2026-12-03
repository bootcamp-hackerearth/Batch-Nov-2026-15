
from collections import namedtuple

# Create a namedtuple to represent each player.
Player = namedtuple("Player", ["name", "points"])

# Store player records.
players = [
    Player("Alex", 450),
    Player("John", 320),
    Player("Sarah", 500),
    Player("David", 275),
    Player("Emma", 420),
]

# Sort players by points in descending order.
leaderboard = sorted(
    players,
    key=lambda player: player.points,
    reverse=True
)

# Display the leaderboard.
print("PLAYER LEADERBOARD")
print("-" * 35)

for rank, player in enumerate(leaderboard, start=1):
    print(f"{rank}. {player.name:<15} {player.points} points")
