# F-07: Recall Scope Report (Impacted Lots, Shipments, and Customers)
try:
    from traceability.trace.forward import trace_forward
except ImportError:
    from forward import trace_forward


def generate_recall_report(suspect_lot_id, genealogy_links, shipments_by_id):
    impacted_lots = list(trace_forward(suspect_lot_id, genealogy_links))
    impacted_set = set(impacted_lots)

    affected_shipments = [
        ship for ship in shipments_by_id.values()
        if ship["lot_id"] in impacted_set
    ]
    affected_customers = sorted({ship["customer_id"] for ship in affected_shipments})

    return {
        "suspect_lot_id": suspect_lot_id,
        "impacted_lots": impacted_lots,
        "affected_shipments": affected_shipments,
        "affected_customers": affected_customers,
    }


if __name__ == "__main__":
    links = [
        {"type": "split", "parent_lot_id": "LOT-001", "child_lot_id": "LOT-001-S1", "qty": 60.0},
        {"type": "consume", "parent_lot_id": "LOT-001-S1", "child_lot_id": "FIN-501", "qty": 40.0},
    ]
    shipments = {
        "SHIP-01": {"ship_id": "SHIP-01", "customer_id": "CUST-ACME", "lot_id": "FIN-501", "qty": 20.0},
        "SHIP-02": {"ship_id": "SHIP-02", "customer_id": "CUST-BETA", "lot_id": "FIN-999", "qty": 10.0},
    }
    report = generate_recall_report("LOT-001", links, shipments)
    print("Recall report:", report)