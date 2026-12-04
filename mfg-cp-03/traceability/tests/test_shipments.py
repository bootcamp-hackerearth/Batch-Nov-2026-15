from datetime import date
from decimal import Decimal

import pytest

from traceability.errors import ConflictError, NotFoundError, ValidationError
from traceability.models import LinkType, LotStatus, SerialStatus
from traceability.production.orders import register_finished_lot
from traceability.shipments.ship import create_shipment


def make_serial(b, po="PO1"):
    lot = b.lot(f"L-{po}")
    b.po(po)
    b.consume(po, lot, 10)
    return b.serial(po), lot


def test_ship_serials_links_shipment_to_serial_order_and_lots(b, store):
    sn, lot = make_serial(b)
    sh = create_shipment(store, "SH1", "C1", [{"serial_no": sn}], date(2026, 3, 5))
    assert (sh.customer_id, sh.ship_date) == ("C1", date(2026, 3, 5))
    assert store.serials[sn].status is SerialStatus.SHIPPED
    line = store.shipment_index.lines_by_ship["SH1"][0]
    assert line.serial_no == sn
    # BR-02: shipped serial -> order -> consumed lot is reachable
    assert store.serials[sn].po_id == "PO1"
    assert store.genealogy.index.consume_by_po["PO1"][0].parent_lot_id == lot.lot_id
    assert any(l.link_type is LinkType.SHIP and l.serial_no == sn for l in store.genealogy)


def test_ship_defaults_to_today(b, store):
    sn, _ = make_serial(b)
    assert create_shipment(store, "SH1", "C1", [{"serial_no": sn}]).ship_date == store.now().date()


def test_ship_lot_quantity_reduces_stock(b, store):
    lot = b.lot("L1", qty=100)
    create_shipment(store, "SH1", "C1", [{"lot_id": lot.lot_id, "qty": 30}])
    assert lot.quantity == 70
    create_shipment(store, "SH2", "C2", [{"lot_id": lot.lot_id, "qty": 70}])
    assert lot.quantity == 0 and lot.status is LotStatus.CONSUMED


def test_ship_finished_goods_lot(b, store):
    b.po("PO1")
    fg = register_finished_lot(store, "PO1", lot_number="FG-L1", quantity=20, unit="pcs")
    create_shipment(store, "SH1", "C1", [{"lot_id": fg.lot_id, "qty": 5}])
    assert fg.quantity == 15


def test_lot_line_over_available_is_422_even_across_lines(b, store):
    lot = b.lot("L1", qty=10)
    with pytest.raises(ValidationError):
        create_shipment(store, "SH1", "C1", [{"lot_id": lot.lot_id, "qty": 6},
                                              {"lot_id": lot.lot_id, "qty": 6}])
    assert lot.quantity == 10


def test_failed_shipment_changes_nothing(b, store):
    sn, _ = make_serial(b)
    held = b.lot("H1")
    from traceability.holds.hold import place_hold
    place_hold(store, held.lot_id)
    with pytest.raises(ConflictError):
        create_shipment(store, "SH1", "C1", [{"serial_no": sn}, {"lot_id": held.lot_id, "qty": 1}])
    assert store.serials[sn].status is SerialStatus.PRODUCED and "SH1" not in store.shipments
    assert not any(l.link_type is LinkType.SHIP for l in store.genealogy)


def test_serial_cannot_ship_twice_or_appear_twice(b, store):
    sn, _ = make_serial(b)
    with pytest.raises(ValidationError):
        create_shipment(store, "SH0", "C1", [{"serial_no": sn}, {"serial_no": sn}])
    create_shipment(store, "SH1", "C1", [{"serial_no": sn}])
    with pytest.raises(ConflictError):
        create_shipment(store, "SH2", "C2", [{"serial_no": sn}])


def test_serial_without_recorded_consumption_cannot_ship(b, store):
    b.po("PO-EMPTY")
    sn = b.serial("PO-EMPTY")
    with pytest.raises(ValidationError) as e:
        create_shipment(store, "SH1", "C1", [{"serial_no": sn}])
    assert "no recorded lot consumption" in e.value.message


def test_scrapped_serial_is_409(b, store):
    sn, _ = make_serial(b)
    store.serials[sn].status = SerialStatus.SCRAPPED
    with pytest.raises(ConflictError):
        create_shipment(store, "SH1", "C1", [{"serial_no": sn}])


@pytest.mark.parametrize("lines", [[], None, [5], [{}], [{"serial_no": "a", "lot_id": "b"}]])
def test_bad_line_shapes_are_422(store, lines):
    with pytest.raises(ValidationError):
        create_shipment(store, "SH1", "C1", lines)


def test_unknown_references_are_404_and_duplicate_ship_id_is_422(b, store):
    with pytest.raises(NotFoundError):
        create_shipment(store, "SH1", "C1", [{"serial_no": "nope"}])
    with pytest.raises(NotFoundError):
        create_shipment(store, "SH1", "C1", [{"lot_id": "nope", "qty": 1}])
    sn, _ = make_serial(b)
    create_shipment(store, "SH1", "C1", [{"serial_no": sn}])
    sn2 = b.serial("PO1")
    with pytest.raises(ValidationError):
        create_shipment(store, "SH1", "C2", [{"serial_no": sn2}])
