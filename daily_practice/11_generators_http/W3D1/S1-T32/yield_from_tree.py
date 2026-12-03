# Recursive tree traversal using 'yield from'
genealogy = {
    "LOT-001": ["LOT-001-S1", "LOT-001-S2"],
    "LOT-001-S1": ["FIN-501"],
}

def trace_forward(lot_id):
    yield lot_id
    for child_id in genealogy.get(lot_id, []):
        yield from trace_forward(child_id)

print("Downstream path:", list(trace_forward("LOT-001")))