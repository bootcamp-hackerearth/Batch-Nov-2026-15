from extensions import db
from models.lot import Lot
from models.genealogy_link import GenealogyLink


def serialize_genealogy_link(link):
    """Convert a genealogy link into a JSON-friendly dictionary."""
    return {
        "link_id": link.link_id,
        "link_type": link.link_type,
        "parent_lot_id": link.parent_lot_id,
        "child_lot_id": link.child_lot_id,
        "po_id": link.po_id,
        "operation_seq": link.operation_seq,
        "serial_no": link.serial_no,
        "qty": float(link.qty) if link.qty is not None else None,
        "reason": link.reason,
    }


def serialize_lot(lot):
    return {
        "lot_id": lot.lot_id,
        "item_id": lot.item_id,
        "lot_number": lot.lot_number,
        "quantity": float(lot.quantity),
        "unit": lot.unit,
        "status": lot.status,
        "supplier_id": lot.supplier_id,
    }


def get_backward_trace(lot_id):
    """Find all parent lots connected to the given lot."""
    target_lot = db.session.get(Lot, lot_id)

    if target_lot is None:
        raise ValueError("Lot not found")

    visited_lots = set()
    visited_links = {}
    pending_lots = [lot_id]

    while pending_lots:
        current_lot_id = pending_lots.pop()

        if current_lot_id in visited_lots:
            continue

        visited_lots.add(current_lot_id)

        links = GenealogyLink.query.filter_by(
            child_lot_id=current_lot_id
        ).all()

        for link in links:
            visited_links[link.link_id] = link

            parent_id = link.parent_lot_id

            if parent_id and parent_id not in visited_lots:
                pending_lots.append(parent_id)

    lots = Lot.query.filter(
        Lot.lot_id.in_(visited_lots)
    ).all()

    return {
        "target_lot_id": lot_id,
        "lots": [serialize_lot(lot) for lot in lots],
        "genealogy_links": [
            serialize_genealogy_link(link)
            for link in visited_links.values()
        ],
    }


def get_forward_trace(lot_id):
    """Find all downstream lots connected to the given lot."""
    target_lot = db.session.get(Lot, lot_id)

    if target_lot is None:
        raise ValueError("Lot not found")

    visited_lots = set()
    visited_links = {}
    pending_lots = [lot_id]

    while pending_lots:
        current_lot_id = pending_lots.pop()

        if current_lot_id in visited_lots:
            continue

        visited_lots.add(current_lot_id)

        links = GenealogyLink.query.filter_by(
            parent_lot_id=current_lot_id
        ).all()

        for link in links:
            visited_links[link.link_id] = link

            child_id = link.child_lot_id

            if child_id and child_id not in visited_lots:
                pending_lots.append(child_id)

    lots = Lot.query.filter(
        Lot.lot_id.in_(visited_lots)
    ).all()

    return {
        "target_lot_id": lot_id,
        "lots": [serialize_lot(lot) for lot in lots],
        "genealogy_links": [
            serialize_genealogy_link(link)
            for link in visited_links.values()
        ],
    }


def get_recall_scope(lot_id):
    """Return downstream lots and related genealogy records for recall."""
    forward_trace = get_forward_trace(lot_id)

    return {
        "target_lot_id": lot_id,
        "affected_lots": forward_trace["lots"],
        "affected_lot_count": len(forward_trace["lots"]),
        "genealogy_links": forward_trace["genealogy_links"],
        "related_serial_numbers": sorted({
            link["serial_no"]
            for link in forward_trace["genealogy_links"]
            if link["serial_no"]
        }),
    }
