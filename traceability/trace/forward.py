# F-06: Forward Trace (Raw Material Lot -> Splits/Merges -> Finished Lots)
from pathlib import Path
import sys
import time

try:
    from traceability.config import RECALL_MAX_DEPTH, TRACE_TIMEOUT_SECONDS
except ImportError:
    sys.path.append(str(Path(__file__).resolve().parents[1]))
    from config import RECALL_MAX_DEPTH, TRACE_TIMEOUT_SECONDS  # type: ignore[no-redef]


def trace_forward(
    lot_id,
    genealogy_links,
    visited=None,
    max_depth=None,
    timeout_seconds=None,
):
    if visited is None:
        visited = set()

    depth_limit = RECALL_MAX_DEPTH if max_depth is None else max_depth
    time_limit = TRACE_TIMEOUT_SECONDS if timeout_seconds is None else timeout_seconds
    deadline = time.monotonic() + float(time_limit)

    stack = [(lot_id, 0)]
    while stack:
        if time.monotonic() > deadline:
            raise TimeoutError("Rejected (408 [Timeout]): Forward trace exceeded configured timeout")

        current_lot_id, depth = stack.pop()
        if current_lot_id in visited:
            continue

        if depth > depth_limit:
            raise ValueError(
                f"Rejected (422 [Depth Limit]): Forward trace exceeded max depth of {depth_limit}"
            )

        visited.add(current_lot_id)
        yield current_lot_id

        child_links = [
            link for link in genealogy_links if link["parent_lot_id"] == current_lot_id
        ]
        for link in reversed(child_links):
            stack.append((link["child_lot_id"], depth + 1))


if __name__ == "__main__":
    links = [
        {"type": "split", "parent_lot_id": "LOT-001", "child_lot_id": "LOT-001-S1", "qty": 60.0},
        {"type": "consume", "parent_lot_id": "LOT-001-S1", "child_lot_id": "FIN-501", "qty": 40.0},
    ]
    impacted_lots = list(trace_forward("LOT-001", links))
    print("Forward trace from LOT-001:", impacted_lots)