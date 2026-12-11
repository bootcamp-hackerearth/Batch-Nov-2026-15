import pytest

from traceability.errors import ValidationError
from traceability.models.lot_models import FinishedSerialLot, RawMaterialLot
from traceability.storage.json_store import empty_state, load_state, save_state
from traceability.utils import chunk_stream, group_links_by_type, make_id_sequence


def test_t08_json_persistence_roundtrip(tmp_path):
    state_file = tmp_path / "traceability_state.json"
    state = empty_state()
    state["lots"]["LOT-001"] = {"item_id": "STEEL-01", "qty": 100.0, "status": "available"}

    save_state(state, state_file)
    reloaded = load_state(state_file)
    assert reloaded == state


def test_t08_oop_models_closure_and_itertools():
    raw_a = RawMaterialLot("LOT-001", "STEEL-01", 100.0, "SUP-A", "BATCH-101")
    raw_b = RawMaterialLot("LOT-001", "STEEL-01", 50.0, "SUP-A", "BATCH-101")
    fin = FinishedSerialLot(
        "FIN-501",
        "GEAR-X",
        2.0,
        "PO-2026-01",
        ["PROD-20261202-000001-6", "GEARX-20261203-000001-7"],
    )

    assert raw_a == raw_b
    assert len(fin) == 2

    with pytest.raises(ValidationError):
        raw_a.qty = -5.0

    next_id = make_id_sequence("LOT")
    assert [next_id(), next_id()] == ["LOT-001", "LOT-002"]
    assert list(chunk_stream([1, 2, 3, 4, 5], 2)) == [(1, 2), (3, 4), (5,)]

    grouped = group_links_by_type([{"type": "split"}, {"type": "consume"}, {"type": "split"}])
    assert len(grouped["split"]) == 2
    assert len(grouped["consume"]) == 1