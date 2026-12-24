"""Acceptance Test T-08: 12-month synthetic dataset & trace SLA benchmark (R-07)."""

from datetime import datetime
from types import GeneratorType
import time

from traceability.data.synthetic_generator import (
    benchmark_link_uuid,
    benchmark_lot_uuid,
    generate_benchmark_dataset,
    stream_synthetic_genealogy_links,
)
from traceability.trace.backward import TRACE_TIMEOUT_SECONDS, backward_trace
from traceability.trace.forward import forward_trace
from traceability.trace.recall import calculate_recall_scope


def test_t08_generator_streams_lazily():
    """Verify synthetic link generator yields records lazily without pre-allocating lists."""
    gen = stream_synthetic_genealogy_links(total_links=100_000)
    assert isinstance(gen, GeneratorType)
    first_link = next(gen)
    assert first_link.link_id == benchmark_link_uuid(1)
    assert first_link.link_type == "SPLIT"


def test_t08_trace_and_recall_complete_well_within_sla():
    """Verify T-08 & R-07: forward trace, backward trace, and recall complete under SLA."""
    dataset = generate_benchmark_dataset(chain_count=400, start_date=datetime(2026, 1, 1, 8, 0))
    links = dataset["links"]
    serials = dataset["serials"]
    lots = dataset["lots"]
    shipments = dataset["shipments"]
    shipment_lines = dataset["shipment_lines"]

    assert len(links) == 1200

    target_raw_lot_id = benchmark_lot_uuid(200, "raw")
    target_split_lot_id = benchmark_lot_uuid(200, "split")
    target_serial = serials[199].serial_no

    start = time.perf_counter()

    fwd = forward_trace(
        target_raw_lot_id,
        links,
        serials=serials,
        shipment_lines=shipment_lines,
        shipments=shipments,
        timeout_seconds=TRACE_TIMEOUT_SECONDS,
    )
    bwd = backward_trace(
        target_serial,
        links,
        serials=serials,
        timeout_seconds=TRACE_TIMEOUT_SECONDS,
    )
    recall = calculate_recall_scope(
        target_raw_lot_id,
        links,
        lots,
        shipment_lines,
        shipments,
        serials=serials,
    )

    elapsed = time.perf_counter() - start

    assert set(fwd["lots"]) == {target_raw_lot_id, target_split_lot_id}
    assert fwd["serials"] == [target_serial]
    assert set(bwd["lots"]) == {target_raw_lot_id, target_split_lot_id}
    assert recall["in_stock_qty"] == 250.0
    assert elapsed < TRACE_TIMEOUT_SECONDS