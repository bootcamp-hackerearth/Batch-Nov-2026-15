# Testing with pytest & Sprint 1 Project Completion

## 1. Testing with pytest

### What is pytest?
`pytest` is a Python testing framework used to test code and check whether functions produce the expected results.

It helps identify bugs and ensures that the application works correctly.

### Installation

```bash
pip install pytest
```

### Key Concepts

- **Test Functions:** Functions whose names start with `test_`.
- **Assertions:** Check whether the actual result matches the expected result.
- **Fixtures:** Provide reusable test data or resources.
- **Test Discovery:** pytest automatically finds test files and functions.
- **Parametrize:** Run the same test with multiple inputs.
- **Exception Testing:** Check whether a function raises the expected exception.
- **Test Coverage:** Measures how much of the code is tested.

### Example: Simple Test

Application code (`calculator.py`):

```python
def add(a, b):
    return a + b
```

Test code (`test_calculator.py`):

```python
from calculator import add

def test_add():
    assert add(10, 20) == 30
```

Run the test:

```bash
pytest
```

### Important pytest Commands

| Command | Purpose |
|---|---|
| `pytest` | Run all tests |
| `pytest -v` | Detailed test output |
| `pytest -q` | Short test output |
| `pytest test_file.py` | Run a specific file |
| `pytest -k add` | Run tests matching a name |
| `pytest --tb=short` | Short error traceback |

### Fixtures Example

Fixtures provide reusable data for test functions.

```python
import pytest

@pytest.fixture
def numbers():
    return [10, 20, 30]

def test_sum(numbers):
    assert sum(numbers) == 60
```

### Parametrize Example

Test multiple inputs using one test function.

```python
import pytest

@pytest.mark.parametrize("a, b, expected", [
    (2, 3, 5),
    (5, 5, 10),
    (10, 20, 30)
])
def test_add(a, b, expected):
    assert a + b == expected
```

---

## 2. Important Testing Concepts

| Concept | Purpose |
|---|---|
| Unit Testing | Test individual functions |
| Integration Testing | Test multiple components together |
| Regression Testing | Ensure existing features still work |
| Assertion | Verify expected results |
| Fixture | Reuse test setup and data |
| Parametrize | Test multiple input combinations |
| Coverage | Measure tested code |

### Why Testing is Important

- Finds errors early.
- Improves code quality.
- Prevents existing features from breaking.
- Makes code easier to maintain.
- Increases application reliability.

---

## 3. Sprint 1 Project Completion

### What is Sprint 1?
Sprint 1 is the first development cycle in an Agile project. It focuses on completing the assigned initial features and delivering a working application.

### Project Completion Activities

1. Review all Sprint 1 requirements and user stories.
2. Check completed and pending tasks.
3. Complete the remaining functionality.
4. Validate user inputs and handle exceptions.
5. Store and retrieve application data.
6. Add appropriate type hints.
7. Write and execute pytest test cases.
8. Fix bugs and retest the application.
9. Update project documentation.
10. Commit and push the final code to GitHub.

### Important Git Commands

```bash
git status
git add .
git commit -m "Complete Sprint 1"
git push
```

### Project Documentation

A good project README should contain:

- Project title and description.
- Features implemented.
- Technologies used.
- Installation instructions.
- How to run the application.
- How to run tests.
- Project folder structure.

---

## 4. Final Revision Checklist

### pytest
- Understand what pytest is.
- Know how to install and run pytest.
- Write test functions using `test_`.
- Use `assert` statements.
- Understand fixtures.
- Understand parametrized testing.
- Test exception handling.

### Sprint 1
- Review all assigned user stories.
- Complete pending features.
- Validate inputs and handle errors.
- Test application functionality.
- Fix bugs.
- Update README documentation.
- Push final code to GitHub.

---