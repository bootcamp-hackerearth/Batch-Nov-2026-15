import dataclasses
from decimal import Decimal

import pytest

from traceability.errors import NotFoundError, ValidationError
from traceability.genealogy import GenealogyLog, record_correction


def test_r04_log_has_no_update_or_delete_api():
    for name in ("update", "delete", "remove", "pop", "clear", "__setitem__", "__delitem__"):
        assert not hasattr(GenealogyLog, name)


def test_r04_link_rows_are_immutable(b, store):
    lot = b.lot("L1")
    b.po("PO1")
    link = b.consume("PO1", lot, 5)
    with pytest.raises(dataclasses.FrozenInstanceError):
        link.qty = Decimal("999")


def test_r04_correction_is_a_new_row_with_reason_and_original_untouched(b, store):
    lot, wrong = b.lot("L1"), b.lot("WRONG")
    b.po("PO1")
    original = b.consume("PO1", wrong, 5)
    snapshot = dataclasses.asdict(original)
    fix = record_correction(store, original.link_id, "operator scanned the wrong lot",
                            parent_lot_id=lot.lot_id)
    assert len(store.genealogy) == 2
    assert fix.link_id != original.link_id and fix.corrects_link_id == original.link_id
    assert fix.reason == "operator scanned the wrong lot" and fix.parent_lot_id == lot.lot_id
    assert dataclasses.asdict(store.genealogy.get(original.link_id)) == snapshot
    # conservative: both the wrong and the corrected lot still trace to PO1
    assert len(store.genealogy.index.consume_by_po["PO1"]) == 2


def test_r04_correction_requires_reason_known_link_and_allowed_fields(b, store):
    lot = b.lot("L1")
    b.po("PO1")
    link = b.consume("PO1", lot, 5)
    for reason in ("", None, "  "):
        with pytest.raises(ValidationError):
            record_correction(store, link.link_id, reason, qty=1)
    with pytest.raises(NotFoundError):
        record_correction(store, "nope", "because")
    with pytest.raises(ValidationError):
        record_correction(store, link.link_id, "because", created_at="x")
    assert len(store.genealogy) == 1


def test_duplicate_link_id_is_rejected(b, store):
    lot = b.lot("L1")
    b.po("PO1")
    link = b.consume("PO1", lot, 5)
    with pytest.raises(ValidationError):
        store.genealogy.append(link)
