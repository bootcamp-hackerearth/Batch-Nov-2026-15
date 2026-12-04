# Testing with pytest

Ensure every function developed during Sprint 1 is covered by unit tests and passes successfully before External Review #1.

---

## Why Testing?

- Verify code correctness
- Detect bugs early
- Prevent regressions
- Improve reliability and maintainability
- Increase confidence during refactoring

---

## pytest Fundamentals

### Test File Naming
```text
test_calculator.py
test_bank_account.py
test_inventory.py
```

### Test Function Naming
```python
def test_deposit():
    pass
```

### Assertions
```python
assert add(2, 3) == 5
```

---

## Fixtures

Fixtures provide reusable test setup.

```python
@pytest.fixture
def account():
    return BankAccount(1000)
```

### Benefits
- Reusable test data
- Cleaner tests
- Reduced duplication

---

## Parametrized Tests

Run the same test with multiple inputs.

```python
@pytest.mark.parametrize(
    "a,b,result",
    [
        (2,3,5),
        (5,5,10),
        (1,4,5)
    ]
)
```

### Benefits
- Better coverage
- Less repetitive code
- Easier maintenance

---

## Testing Exceptions

Verify expected errors using:

```python
with pytest.raises(SomeError):
    function()
```

### Examples
- Invalid amount
- Negative quantity
- Invalid lot operation
- Business rule violations

---

## Good Test Practices

- One responsibility per test
- Use meaningful test names
- Test valid and invalid cases
- Test edge cases
- Keep tests independent

---
