"""W3D3 - S1-T38 (Part 3): Memory-efficient line-by-line file reader generator."""

from collections.abc import Iterator
from pathlib import Path


def stream_lines(filepath: str | Path, skip_blank: bool = True) -> Iterator[str]:
    """Yield stripped lines from a file one by one without loading the whole file."""
    path = Path(filepath)
    with path.open(mode="r", encoding="utf-8") as handle:
        for line in handle:
            cleaned = line.rstrip("\r\n")
            if skip_blank and not cleaned.strip():
                continue
            yield cleaned


def filter_error_lines(filepath: str | Path, keyword: str = "ERROR") -> Iterator[str]:
    """Chain generator pipeline to yield only lines containing `keyword`."""
    for line in stream_lines(filepath):
        if keyword in line:
            yield line


if __name__ == "__main__":
    sample_log = Path(__file__).parent / "sample_plant.log"
    sample_log.write_text(
        "2026-12-03 08:00:01 INFO Lot LOT-101 received\n"
        "\n"
        "2026-12-03 08:05:12 ERROR Lot LOT-102 failed check digit validation\n"
        "2026-12-03 08:10:45 INFO PO-501 started\n"
        "2026-12-03 08:15:30 ERROR Lot LOT-105 is on hold\n",
        encoding="utf-8",
    )

    print("All non-empty lines:")
    for entry in stream_lines(sample_log):
        print(" ", entry)

    print("\nFiltered ERROR lines:")
    for err in filter_error_lines(sample_log):
        print(" ", err)