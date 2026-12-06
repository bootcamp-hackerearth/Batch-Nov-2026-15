from traceability.trace.forward import trace_forward
from traceability.trace.recall import generate_recall_report


def test_t06_forward_trace_and_recall_isolation(factory_genealogy_state):
    impacted = list(trace_forward("LOT-001", factory_genealogy_state["genealogy_links"]))
    assert set(impacted) == {"LOT-001", "LOT-001-S1", "LOT-001-S2", "FIN-501"}

    report = generate_recall_report(
        "LOT-001",
        factory_genealogy_state["genealogy_links"],
        factory_genealogy_state["shipments"],
        lots_by_id=factory_genealogy_state["lots"],
    )
    assert report["affected_customers"] == ["CUST-ACME"]
    assert len(report["affected_shipments"]) == 1
    assert report["affected_shipments"][0]["ship_id"] == "SHIP-01"
    assert report["affected_serials"] == ["PROD-20261202-000001-6"]
    assert report["qty_in_stock"] == 90.0