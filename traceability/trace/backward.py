# F-06: Recursive Backward Trace (Finished Lot -> Sub-Assemblies -> Raw Material Lots)
from collections.abc import Iterator
from pathlib import Path
import sys
from typing import Any

try:
    from traceability.utils import timed_generator
except ImportError:
    sys.path.append(str(Path(__file__).resolve().parents[1]))
    from utils import timed_generator  # type: ignore[no-redef]


def _walk_backward(
    lot_id: str,
    genealogy_links: list[dict[str, Any]],
    visited: set[str],
) -> Iterator[dict[str, Any]]:
    if lot_id in visited:
        return
    visited.add(lot_id)

    for link in genealogy_links:
        if link["child_lot_id"] == lot_id:
            parent_id = link["parent_lot_id"]
            yield link
            yield from _walk_backward(parent_id, genealogy_links, visited)


@timed_generator
def trace_backward(
    lot_id: str,
    genealogy_links: list[dict[str, Any]],
    visited: set[str] | None = None,
) -> Iterator[dict[str, Any]]:
    """Lazily yield upstream genealogy edges from finished lot back to raw material lots."""
    seen: set[str] = visited if visited is not None else set()
    yield from _walk_backward(lot_id, genealogy_links, seen)


if __name__ == "__main__":
    links = [
        {"type": "split", "parent_lot_id": "LOT-001", "child_lot_id": "LOT-001-S1", "qty": 60.0},
        {"type": "consume", "parent_lot_id": "LOT-001-S1", "child_lot_id": "FIN-501", "qty": 40.0},
    ]
    upstream_chain = list(trace_backward("FIN-501", links))
    print("Backward trace for FIN-501:", upstream_chain)
    print("Decorator stats:", trace_backward.last_stats)  # type: ignore[attr-defined]