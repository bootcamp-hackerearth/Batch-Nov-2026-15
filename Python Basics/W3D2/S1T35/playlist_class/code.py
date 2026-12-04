class Playlist:
    def __init__(self, songs):
        self.songs = songs

    def __len__(self):
        return len(self.songs)

    def __iter__(self):
        return iter(self.songs)

    def __contains__(self, song):
        return song in self.songs


playlist = Playlist([
    "Perfect",
    "Believer",
    "Shape of You",
    "Memories"
])

# Length
print(len(playlist))

# Iteration
for song in playlist:
    print(song)

# Membership
print("Believer" in playlist)
print("Animals" in playlist)