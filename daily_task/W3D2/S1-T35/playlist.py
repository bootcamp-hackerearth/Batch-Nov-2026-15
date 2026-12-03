"""W3D2 - S1-T35: Playlist container implementing __len__, __iter__, and __contains__."""

from collections.abc import Iterator


class Playlist:
    """Collection of audio tracks supporting len(), iteration, and 'in' membership checks."""

    def __init__(self, name: str, tracks: list[str] | None = None) -> None:
        if not name or not name.strip():
            raise ValueError("Playlist name cannot be empty")
        self.name = name.strip()
        self._tracks: list[str] = list(tracks) if tracks else []

    def add_track(self, track: str) -> None:
        if not track or not track.strip():
            raise ValueError("Track title cannot be empty")
        self._tracks.append(track.strip())

    def __len__(self) -> int:
        return len(self._tracks)

    def __iter__(self) -> Iterator[str]:
        return iter(self._tracks)

    def __contains__(self, item: object) -> bool:
        return item in self._tracks

    def __repr__(self) -> str:
        return f"Playlist(name={self.name!r}, tracks={self._tracks!r})"

    def __str__(self) -> str:
        return f"{self.name} ({len(self)} tracks)"


if __name__ == "__main__":
    pl = Playlist("Focus Coding", ["Lo-Fi Beats", "Deep Synth", "Rain Sounds"])
    pl.add_track("Ambient Piano")
    print(pl)
    print("Count:", len(pl))
    print("Has 'Deep Synth':", "Deep Synth" in pl)
    for idx, song in enumerate(pl, start=1):
        print(f"  {idx}. {song}")