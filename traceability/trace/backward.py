# F-06: Backward Trace (Serial / Finished Lot -> Sub-Assemblies -> Raw Material Lots)
from collections.abc import Iterable, Iterator
from pathlib import Path
import sys
import time
from typing import Any

try:
    from traceability.config import RECALL_MAX_DEPTH, TRACE_TIMEOUT_SECONDS
    from traceability.utils import timed_generator
except ImportError:
    sys.path.append(str(Path(__file__).resolve().parents[1]))
    from config import RECALL_MAX_DEPTH, TRACE_TIMEOUT_SECONDS  # type: ignore[no-redef]
    from utils import timed_generator  # type: ignore[no-redef]


def resolve_lot_id_from_target(
    target_id: str,
    serials_by_id: dict[str, Any] | Iterable[dict[str, Any]] | None = None,
) -> str:
    """Resolve a serial number to its finished lot ID, or return target_id unchanged."""
    if not serials_by_id:
        return target_id

    if isinstance(serials_by_id, dict):
        if target_id in serials_by_id:
            entry = serials_by_id[target_id]
            if isinstance(entry, dict) and entry.get("lot_id"):
                return str(entry["lot_id"])
            if isinstance(entry, str):
                return entry
            if hasattr(entry, "lot_id"):
                return str(getattr(entry, "lot_id"))

        for entry in serials_by_id.values():
            if isinstance(entry, dict) and (
                entry.get("serial_no") == target_id or entry.get("serial_id") == target_id
            ):
                if entry.get("lot_id"):
                    return str(entry["lot_id"])
    else:
        for entry in serials_by_id:
            if isinstance(entry, dict) and (
                entry.get("serial_no") == target_id or entry.get("serial_id") == target_id
            ):
                if entry.get("lot_id"):
                    return str(entry["lot_id"])

    return target_id


def _walk_backward(
    lot_id: str,
    genealogy_links: list[dict[str, Any]],
    visited: set[str],
    max_depth: int,
    deadline: float,
) -> Iterator[dict[str, Any]]:
    stack: list[tuple[str, dict[str, Any] | None, int]] = [(lot_id, None, 0)]

    while stack:
        if time.monotonic() > deadline:
            raise TimeoutError("Rejected (408 [Timeout]): Backward trace exceeded configured timeout")

        current_lot_id, incoming_link, depth = stack.pop()

        if incoming_link is not None:
            if depth > max_depth:
                raise ValueError(
                    f"Rejected (422 [Depth Limit]): Backward trace exceeded max depth of {max_depth}"
                )
            yield incoming_link

        if current_lot_id in visited:
            continue
        visited.add(current_lot_id)

        matching_links = [
            link for link in genealogy_links if link["child_lot_id"] == current_lot_id
        ]
        for link in reversed(matching_links):
            stack.append((link["parent_lot_id"], link, depth + 1))


@timed_generator
def trace_backward(
    lot_id: str,
    genealogy_links: list[dict[str, Any]],
    visited: set[str] | None = None,
    serials_by_id: dict[str, Any] | Iterable[dict[str, Any]] | None = None,
    max_depth: int | None = None,
    timeout_seconds: float | None = None,
) -> Iterator[dict[str, Any]]:
    """Lazily yield upstream genealogy edges from a serial or finished lot back to raw lots."""
    seen: set[str] = visited if visited is not None else set()
    depth_limit = RECALL_MAX_DEPTH if max_depth is None else max_depth
    time_limit = TRACE_TIMEOUT_SECONDS if timeout_seconds is None else timeout_seconds
    deadline = time.monotonic() + float(time_limit)

    resolved_lot_id = resolve_lot_id_from_target(lot_id, serials_by_id)
    yield from _walk_backward(resolved_lot_id, genealogy_links, seen, depth_limit, deadline)


if __name__ == "__main__":
    links = [
        {"type": "split", "parent_lot_id": "LOT-001", "child_lot_id": "LOT-001-S1", "qty": 60.0},
        {"type": "consume", "parent_lot_id": "LOT-001-S1", "child_lot_id": "FIN-501", "qty": 40.0},
    ]
    serials = {
        "PROD-20261202-000001-6": {"serial_no": "PROD-20261202-000001-6", "lot_id": "FIN-501"}
    }
    upstream_chain = list(trace_backward("PROD-20261202-000001-6", links, serials_by_id=serials))
    print("Backward trace for serial:", upstream_chain)
    print("Decorator stats:", trace_backward.last_stats)  # type: ignore[attr-defined]