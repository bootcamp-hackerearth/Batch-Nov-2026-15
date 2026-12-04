# Pytest Testing – Production Traceability & Lot Genealogy

## 1. Introduction
Pytest is a Python testing framework used to verify that the project functions work correctly and produce the expected results.

## 2. Installation
```bash
pip install pytest
```

## 3. Test File Structure
```text
production_traceability/
│
├── models.py
├── main.py
└── tests/
    └── test_project.py
```

## 4. Testing Concepts Used

- **Test Functions:** Created test functions with the `test_` prefix.
- **Assertions:** Used `assert` statements to verify expected results.
- **Fixtures:** Used `capsys` to capture and check printed output.
- **Unit Testing:** Tested individual classes and functionality independently.
- **Test Execution:** Executed test cases using pytest.

![alt text](image.png)

## 5. Test Cases Implemented

| Module | Test Cases |
|---|---|
| Lot Management | Lot creation and display |
| Production Management | Production order creation |
| Serial Management | Serial creation and generation |
| Shipment Management | Shipment creation |
| Backward Trace | Lot and production order relationship |
| Forward Trace | Identification of affected serials |
| Hold / Release | Lot status changes |
| Quantity Validation | Positive quantity verification |

**Total: 11 test cases**

## 6. Running Tests

Run all project tests:

```bash
python -m pytest -v
```

Run a specific test file:

```bash
python -m pytest tests/test_project.py -v
```

Pytest was used to perform basic unit testing of the Production Traceability & Lot Genealogy project. The tests validate object creation, serial generation, shipment records, traceability relationships, lot status and quantity values.