# F-06: Recursive Backward Trace (Finished Lot -> Sub-Assemblies -> Raw Material Lots)


def trace_backward(lot_id, genealogy_links, visited=None):
    if visited is None:
        visited = set()
    if lot_id in visited:
        return
    visited.add(lot_id)

    for link in genealogy_links:
        if link["child_lot_id"] == lot_id:
            parent_id = link["parent_lot_id"]
            yield link
            yield from trace_backward(parent_id, genealogy_links, visited)


if __name__ == "__main__":
    links = [
        {"type": "split", "parent_lot_id": "LOT-001", "child_lot_id": "LOT-001-S1", "qty": 60.0},
        {"type": "consume", "parent_lot_id": "LOT-001-S1", "child_lot_id": "FIN-501", "qty": 40.0},
    ]
    upstream_chain = list(trace_backward("FIN-501", links))
    print("Backward trace for FIN-501:", upstream_chain)