# Traceability matrix (requirement -> test)

All tests are in `traceability/tests/`. "Status" reflects the last run (see completion report).

| Requirement | Description | Test(s) | Status |
|---|---|---|---|
| BR-01 | Every consumed lot recorded against the producing order | `test_consume::test_consumption_is_recorded_and_reduces_quantity`, `::test_same_lot_at_several_operations_gives_several_rows` | Passing |
| BR-02 | Finished goods lots/serials linked to shipments | `test_shipments::test_ship_serials_links_shipment_to_serial_order_and_lots`, `::test_ship_finished_goods_lot`, `::test_serial_without_recorded_consumption_cannot_ship` | Passing |
| BR-03 | Genealogy queryable both ways | T-04, T-05 (below), `test_forward_trace`, `test_backward_trace` | Passing |
| F-01 / R-03 | Lot master, unique per item+supplier | `test_lots.py` | Passing |
| F-02 / R-08 | Serial format and check digit | `test_serials.py` (T-07) | Passing |
| F-03 | Consumption | `test_consume.py` (T-03) | Passing |
| F-04 / R-01 | Split and merge | `test_split_merge.py` (T-01, T-02) | Passing |
| F-05 | Shipment | `test_shipments.py` | Passing |
| F-06 / R-05 | Trace queries, no pruning | `test_backward_trace.py` (T-04), `test_forward_trace.py` (T-05, `test_r05_no_pruning...`) | Passing |
| F-07 / R-06 | Recall scope | `test_recall.py` (T-06) | Passing |
| F-08 / R-02 | Hold and release | `test_holds.py`, AC-02 | Passing |
| R-04 | Append-only genealogy | `test_genealogy.py` | Passing |
| R-07 | 12 months under 5 minutes | `test_synthetic_and_performance.py` (T-08), `test_backward_trace::test_timeout_guard` | Passing |
| AC-01 | Defective lot -> all finished lots and shipments listed | `test_forward_trace::test_t05...`, `test_recall.py` | Passing |
| AC-02 | Held lot cannot be issued until released | `test_holds::test_ac02_held_lot_cannot_be_issued_until_released` | Passing |
| S1-T09 | Settings | `test_config.py` | Passing |
