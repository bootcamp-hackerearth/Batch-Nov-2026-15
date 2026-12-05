import pytest

from traceability.lots.split import split_lot


@pytest.mark.parametrize(
    "bad_quantities",
    [
        [60.0, 30.0],
        [70.0, 40.0],
        [100.0],
        [60.0, 0.0, 40.0],
        [-10.0, 110.0],
    ],
)
def test_t02_reject_invalid_split_quantities(sample_raw_lot, bad_quantities):
    with pytest.raises(ValueError, match="422"):
        split_lot(sample_raw_lot, bad_quantities)