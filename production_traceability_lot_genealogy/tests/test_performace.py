
import json
import os
import time
from collections import defaultdict, deque

from trace.traceability import (
    build_genealogy_indexes,
    get_descendant_lots,
    get_ancestor_lots
)

DATA_FILE = "data/synthetic/performance_links.jsonl"

EXPECTED_LINKS = 1_000_000
SLA_SECONDS = 300


def load_genealogy_index():
    graph = defaultdict(list)
    count = 0

    with open(DATA_FILE, "r") as file:
        for line in file:
            link = json.loads(line)

            graph[link["parent_lot_id"]].append(
                link["child_lot_id"]
            )

            count += 1

    return graph, count


def forward_trace(graph, start_lot):
    visited = set()
    queue = deque([start_lot])

    while queue:
        current = queue.popleft()

        if current in visited:
            continue

        visited.add(current)

        for child in graph.get(current, []):
            if child not in visited:
                queue.append(child)

    return visited


def test_t08_performance():
    if not os.path.exists(DATA_FILE):
        raise FileNotFoundError(
            "Generate performance data first."
        )

    graph, count = load_genealogy_index()

    assert count == EXPECTED_LINKS

    start_time = time.perf_counter()

    result = forward_trace(
        graph,
        "LOT-0000000"
    )

    elapsed_time = time.perf_counter() - start_time

    print("\n===== T-08 PERFORMANCE TEST =====")
    print("Total genealogy links:", count)
    print("Trace results:", len(result))
    print("Execution time:", round(elapsed_time, 2), "seconds")
    print("SLA limit:", SLA_SECONDS, "seconds")

    assert len(result) == EXPECTED_LINKS + 1
    assert elapsed_time < SLA_SECONDS, (
        "R-07 SLA FAILED: Trace exceeded 5 minutes"
    )

    print("R-07 SLA: PASSED")


def test_t08_performance():

    assert os.path.exists(DATA_FILE), (
        "Performance dataset not found. Generate it first."
    )

    data = {"genealogy_links": []}

    # Load generated genealogy relationships
    with open(DATA_FILE, "r") as file:
        for line in file:
            data["genealogy_links"].append(json.loads(line))

    assert len(data["genealogy_links"]) == EXPECTED_LINKS

    print("\n===== T-08 PERFORMANCE TEST =====")

    start_time = time.perf_counter()

    # Build indexes
    indexes = build_genealogy_indexes(data)

    # Forward trace
    forward_result = get_descendant_lots(
        data,
        "LOT-0000000",
        indexes
    )

    # Backward trace
    backward_result = get_ancestor_lots(
        data,
        ["LOT-1000000"],
        indexes
    )

    elapsed_time = time.perf_counter() - start_time

    print("Total genealogy links:", EXPECTED_LINKS)
    print("Forward trace results:", len(forward_result))
    print("Backward trace results:", len(backward_result))
    print("Execution time:", round(elapsed_time, 2), "seconds")
    print("SLA limit:", SLA_SECONDS, "seconds")

    assert len(forward_result) == EXPECTED_LINKS + 1
    assert len(backward_result) == EXPECTED_LINKS + 1

    assert elapsed_time < SLA_SECONDS, (
        "R-07 SLA FAILED: Execution exceeded 300 seconds"
    )

    print("R-07 SLA: PASSED")
