"""Memory-efficient synthetic genealogy generator for 12-month SLA benchmarks (T-08, R-07)."""

from collections.abc import Iterator
from datetime import datetime, timedelta
from itertools import islice
import uuid

from traceability.lots.lot import Lot
from traceability.serials.check_digit import calculate_check_digit
from traceability.serials.serial import Serial
from traceability.shipments.shipment import Shipment
from traceability.shipments.shipment_line import ShipmentLine
from traceability.trace.genealogy_link import GenealogyLink

BENCHMARK_NAMESPACE = uuid.UUID("a0000000-0000-4000-8000-000000000042")


def benchmark_lot_uuid(chain_index: int, kind: str) -> str:
    """Return a deterministic UUID v5 for a synthetic lot."""
    return str(uuid.uuid5(BENCHMARK_NAMESPACE, f"lot:{kind}:{chain_index}"))


def benchmark_link_uuid(seq_index: int) -> str:
    """Return a deterministic UUID v5 for a synthetic genealogy link."""
    return str(uuid.uuid5(BENCHMARK_NAMESPACE, f"link:{seq_index}"))


def format_valid_serial(product_code: str, prod_date: datetime, seq_num: int) -> str:
    """Build a valid serial number with a verified check digit (R-08)."""
    base = f"{product_code}-{prod_date.strftime('%Y%m%d')}-{seq_num:06d}"
    return f"{base}-{calculate_check_digit(base)}"


def stream_synthetic_genealogy_links(
    total_links: int = 10_000,
    start_date: datetime = datetime(2026, 1, 1, 8, 0),
) -> Iterator[GenealogyLink]:
    """Lazily yield chronological genealogy records spanning 12 months."""
    if total_links <= 0:
        raise ValueError("total_links must be positive")

    link_seq = 1
    chain_index = 1
    span_minutes = 365 * 24 * 60

    while link_seq <= total_links:
        offset_minutes = int((link_seq / max(total_links, 1)) * span_minutes)
        ts = start_date + timedelta(minutes=offset_minutes)

        raw_lot_id = benchmark_lot_uuid(chain_index, "raw")
        split_lot_id = benchmark_lot_uuid(chain_index, "split")
        po_id = f"PO-{100_000 + chain_index}"
        serial_no = format_valid_serial("PROD", ts, chain_index)

        yield GenealogyLink(
            link_id=benchmark_link_uuid(link_seq),
            link_type="SPLIT",
            parent_lot_id=raw_lot_id,
            child_lot_id=split_lot_id,
            po_id=None,
            operation_seq=None,
            serial_no=None,
            qty=100.0,
            created_at=ts,
        )
        link_seq += 1
        if link_seq > total_links:
            break

        yield GenealogyLink(
            link_id=benchmark_link_uuid(link_seq),
            link_type="CONSUMPTION",
            parent_lot_id=split_lot_id,
            child_lot_id=None,
            po_id=po_id,
            operation_seq=10,
            serial_no=None,
            qty=50.0,
            created_at=ts + timedelta(minutes=15),
        )
        link_seq += 1
        if link_seq > total_links:
            break

        yield GenealogyLink(
            link_id=benchmark_link_uuid(link_seq),
            link_type="OUTPUT",
            parent_lot_id=split_lot_id,
            child_lot_id=None,
            po_id=po_id,
            operation_seq=20,
            serial_no=serial_no,
            qty=1.0,
            created_at=ts + timedelta(minutes=30),
        )
        link_seq += 1
        chain_index += 1


def generate_benchmark_dataset(
    chain_count: int = 500,
    start_date: datetime = datetime(2026, 1, 1, 8, 0),
) -> dict:
    """Materialize a complete multi-chain dataset (lots, serials, links, shipments) for T-08."""
    total_links = chain_count * 3
    links = list(islice(stream_synthetic_genealogy_links(total_links, start_date), total_links))
    lots: list[Lot] = []
    serials: list[Serial] = []
    shipments: list[Shipment] = []
    shipment_lines: list[ShipmentLine] = []
    span_minutes = 365 * 24 * 60

    for idx in range(1, chain_count + 1):
        first_link_seq = (idx - 1) * 3 + 1
        offset_minutes = int((first_link_seq / max(total_links, 1)) * span_minutes)
        ts = start_date + timedelta(minutes=offset_minutes)

        raw_lot_id = benchmark_lot_uuid(idx, "raw")
        split_lot_id = benchmark_lot_uuid(idx, "split")
        po_id = f"PO-{100_000 + idx}"
        ship_id = f"SHIP-{500_000 + idx}"
        customer_id = f"CUST-{9000 + (idx % 25)}"
        serial_no = format_valid_serial("PROD", ts, idx)

        lots.append(
            Lot(raw_lot_id, "ITEM-COMP-01", f"RAW-{idx:05d}", 200.0, "kg", "available", "SUP-001", f"SUP-{idx}", ts)
        )
        lots.append(
            Lot(split_lot_id, "ITEM-COMP-01", f"SPL-{idx:05d}", 50.0, "kg", "available", "SUP-001", f"SUP-{idx}", ts)
        )
        serials.append(Serial(serial_no, "ITEM-PROD-01", po_id, ts + timedelta(minutes=30), "shipped"))
        shipments.append(Shipment(ship_id, customer_id, ts + timedelta(hours=2)))
        shipment_lines.append(ShipmentLine(ship_id, serial_no, None, 1.0))

    return {
        "lots": lots,
        "serials": serials,
        "links": links,
        "shipments": shipments,
        "shipment_lines": shipment_lines,
    }