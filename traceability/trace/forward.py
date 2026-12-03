# F-06: Recursive Forward Trace (Raw Material Lot -> Splits/Merges -> Finished Lots)


def trace_forward(lot_id, genealogy_links, visited=None):
    if visited is None:
        visited = set()
    if lot_id in visited:
        return
    visited.add(lot_id)

    yield lot_id
    for link in genealogy_links:
        if link["parent_lot_id"] == lot_id:
            yield from trace_forward(link["child_lot_id"], genealogy_links, visited)


if __name__ == "__main__":
    links = [
        {"type": "split", "parent_lot_id": "LOT-001", "child_lot_id": "LOT-001-S1", "qty": 60.0},
        {"type": "consume", "parent_lot_id": "LOT-001-S1", "child_lot_id": "FIN-501", "qty": 40.0},
    ]
    impacted_lots = list(trace_forward("LOT-001", links))
    print("Forward trace from LOT-001:", impacted_lots)