import time
from datetime import date

import pytest

from traceability import config
from traceability.data.synthetic.generator import BOM, COMPONENTS, PRODUCTS, generate_dataset
from traceability.trace.backward import trace_backward
from traceability.trace.forward import trace_forward
from traceability.trace.recall import recall_scope


@pytest.fixture(scope="module")
def small():
    return generate_dataset(seed=42, target_links=20_000)


def test_dataset_shape_is_as_specified(small):
    items = {l.item_id for l in small.store.lots.values() if l.item_id.startswith("COMP-")}
    assert items == set(COMPONENTS) and len(COMPONENTS) == 10 and len(PRODUCTS) == 3
    assert len(small.store.genealogy) >= 20_000
    dates = [p.started_at.date() for p in small.store.production_orders.values() if p.started_at]
    assert (max(dates) - min(dates)).days >= 330        # spans about 12 months


def test_generator_is_deterministic():
    a = generate_dataset(seed=42, target_links=3_000)
    b = generate_dataset(seed=42, target_links=3_000)
    assert [l.link_id for l in a.store.genealogy][-50:] == [l.link_id for l in b.store.genealogy][-50:]
    assert sorted(a.store.serials) == sorted(b.store.serials)


def test_scripted_scenarios_match_known_answers(small):
    s, sc = small.store, small.scenarios
    r = trace_backward(s, serial=sc["T04"]["serial"])
    assert set(r["lots"]) == sc["T04"]["lots"] and set(r["production_orders"]) == sc["T04"]["pos"]

    r = trace_forward(s, sc["T05"]["lot"])
    assert set(r["serials"]) == sc["T05"]["serials"] and set(r["customers"]) == sc["T05"]["customers"]
    assert set(r["shipments"]) == sc["T05"]["shipments"]

    r = recall_scope(s, sc["T06"]["lot_number"])
    k = sc["T06"]
    assert set(r["serials"]) == k["serials"] and set(r["customers"]) == k["customers"]
    assert not (set(r["serials"]) & k["excluded_serials"]) and not (set(r["customers"]) & k["excluded_customers"])
    assert r["in_stock_qty"] == k["in_stock_qty"]

    r = recall_scope(s, "SC4-A")
    k = sc["SPLIT"]
    assert set(r["production_orders"]) == k["pos"] and set(r["serials"]) == k["serials"]
    assert set(r["customers"]) == k["customers"] and r["in_stock_qty"] == k["in_stock_qty"]

    r = trace_backward(s, serial=sc["MERGE"]["serial"])
    assert set(r["lots"]) == sc["MERGE"]["lots"] and set(r["production_orders"]) == sc["MERGE"]["pos"]


def test_bulk_rows_follow_the_bom(small):
    sample = small.bulk_sample
    r = trace_backward(small.store, serial=sample["serial_no"])
    items = {small.store.lots[i].item_id for i in r["lots"]}
    product = small.store.serials[sample["serial_no"]].item_id
    assert items == set(BOM[product])


@pytest.mark.slow
def test_t08_trace_of_12_months_and_1m_links_under_5_minutes():
    ds = generate_dataset(seed=42, target_links=1_000_000)
    assert len(ds.store.genealogy) >= 1_000_000
    limit = config.settings.trace_timeout_seconds            # R-07: 300 s
    sample = ds.bulk_sample

    t = time.perf_counter()
    fwd = trace_forward(ds.store, sample["lot_id"])
    bwd = trace_backward(ds.store, serial=sample["serial_no"])
    rec = recall_scope(ds.store, ds.store.lots[sample["lot_id"]].lot_number)
    elapsed = time.perf_counter() - t

    assert elapsed < limit
    assert len(fwd["serials"]) > 1000 and fwd["customers"] and bwd["lots"] and rec["serials"]
    print(f"T-08: {len(ds.store.genealogy):,} links, forward+backward+recall in {elapsed:.3f}s")
