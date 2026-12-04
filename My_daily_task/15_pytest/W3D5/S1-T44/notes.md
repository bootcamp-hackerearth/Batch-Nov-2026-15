# Testing with pytest & Sprint 1 Completion

## 1. Writing pytest Tests for the CLI

### What to Practice
- Create test files using the `test_*.py` naming convention.
- Write test functions using assertions.
- Use fixtures to create reusable test data.
- Use parametrized tests to validate multiple inputs efficiently.

### Example Fixture
```python
import pytest

@pytest.fixture
def sample_lot():
    return {"lot_id": "LOT001", "qty": 100}
```

### Example Parametrized Test
```python
import pytest

@pytest.mark.parametrize("qty,expected", [
    (100, True),
    (50, True),
    (-1, False)
])
def test_validate_quantity(qty, expected):
    assert validate_quantity(qty) == expected
```

### Learning Outcome
- Reusable test setup
- Reduced duplicate code
- Broader test coverage

---

## 2. Testing Custom Exceptions

### What to Practice
- Verify business rule validations.
- Ensure expected exceptions are raised.

### Example
```python
import pytest

def test_invalid_amount():
    with pytest.raises(InvalidAmountError):
        withdraw(-100)
```

### Project Usage
- Invalid lot quantity
- Consuming held lots
- Invalid genealogy links
- Business rule enforcement

### Learning Outcome
- Safer validation logic
- Reliable error handling

---
