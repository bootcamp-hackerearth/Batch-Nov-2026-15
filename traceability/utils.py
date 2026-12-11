# MFG-CP-03 Closures, Decorators (@functools.wraps), and itertools Stream Helpers
from collections.abc import Callable, Iterable, Iterator
import functools
import itertools
from pathlib import Path
import sys
import time
from typing import Any, ParamSpec, TypeVar

try:
    from traceability.errors import ValidationError
except ImportError:
    sys.path.append(str(Path(__file__).resolve().parent))
    from errors import ValidationError  # type: ignore[no-redef]

P = ParamSpec("P")
R = TypeVar("R")
T = TypeVar("T")


def make_id_sequence(prefix: str, start: int = 1, width: int = 3) -> Callable[[], str]:
    """Closure factory maintaining private counter state for sequential factory IDs."""
    if not prefix or not prefix.strip():
        raise ValidationError("Rejected (422): ID prefix is required")
    if start < 1 or width < 1:
        raise ValidationError("Rejected (422): Start and width must be positive integers")

    current: int = start - 1
    clean_prefix: str = prefix.strip()

    def next_id() -> str:
        nonlocal current
        current += 1
        return f"{clean_prefix}-{current:0{width}d}"

    return next_id


def audit_call(func: Callable[P, R]) -> Callable[P, R]:
    """Decorator that logs execution timing and status in a private closure list."""
    history: list[dict[str, Any]] = []

    @functools.wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> R:
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed_ms = round((time.perf_counter() - start) * 1000, 4)
        history.append({
            "function": func.__name__,
            "elapsed_ms": elapsed_ms,
            "status": "ok",
        })
        return result

    wrapper.audit_history = history  # type: ignore[attr-defined]
    return wrapper


def timed_generator(
    func: Callable[P, Iterator[T]],
) -> Callable[P, Iterator[T]]:
    """Decorator for generator functions that tracks yielded item count and total duration."""
    stats: dict[str, Any] = {
        "function": func.__name__,
        "items_yielded": 0,
        "elapsed_ms": 0.0,
    }

    @functools.wraps(func)
    def wrapper(*args: P.args, **kwargs: P.kwargs) -> Iterator[T]:
        start = time.perf_counter()
        count = 0
        try:
            for item in func(*args, **kwargs):
                count += 1
                yield item
        finally:
            stats["items_yielded"] = count
            stats["elapsed_ms"] = round((time.perf_counter() - start) * 1000, 4)

    wrapper.last_stats = stats  # type: ignore[attr-defined]
    return wrapper


def chunk_stream(iterable: Iterable[T], batch_size: int) -> Iterator[tuple[T, ...]]:
    """Lazily split any iterable into fixed-size tuples using itertools.islice."""
    if batch_size <= 0:
        raise ValidationError("Rejected (422): Batch size must be greater than 0")

    iterator = iter(iterable)
    while True:
        batch = tuple(itertools.islice(iterator, batch_size))
        if not batch:
            break
        yield batch


def group_links_by_type(
    genealogy_links: Iterable[dict[str, Any]],
) -> dict[str, list[dict[str, Any]]]:
    """Group genealogy links by link['type'] using itertools.groupby."""
    sorted_links = sorted(genealogy_links, key=lambda link: str(link.get("type", "unknown")))
    return {
        link_type: list(group)
        for link_type, group in itertools.groupby(
            sorted_links,
            key=lambda link: str(link.get("type", "unknown")),
        )
    }


def flatten_serial_batches(*batches: Iterable[str]) -> Iterator[str]:
    """Lazily chain multiple serial batches into a single stream."""
    return itertools.chain.from_iterable(batches)


if __name__ == "__main__":
    # 1. Closure demo
    next_lot = make_id_sequence("LOT")
    print("Generated IDs:", next_lot(), next_lot(), next_lot())

    # 2. Decorator demo
    @audit_call
    def compute_yield_pct(good: float, planned: float) -> float:
        return round((good / planned) * 100, 2)

    print("Yield %:", compute_yield_pct(48.0, 50.0))
    print("Decorator audit history:", compute_yield_pct.audit_history)  # type: ignore[attr-defined]

    # 3. itertools helpers demo
    serials = [f"GEARX-20261204-00000{i}-{i}" for i in range(1, 6)]
    print("Chunked serials (size=2):", list(chunk_stream(serials, 2)))

    sample_links = [
        {"type": "consume", "parent_lot_id": "LOT-001-S1", "child_lot_id": "FIN-501", "qty": 40.0},
        {"type": "split", "parent_lot_id": "LOT-001", "child_lot_id": "LOT-001-S1", "qty": 60.0},
        {"type": "split", "parent_lot_id": "LOT-001", "child_lot_id": "LOT-001-S2", "qty": 40.0},
    ]
    grouped = group_links_by_type(sample_links)
    print("Grouped link counts:", {k: len(v) for k, v in grouped.items()})