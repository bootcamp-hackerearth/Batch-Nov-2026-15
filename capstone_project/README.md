
# Production Traceability and Lot Genealogy

## 1. Project Overview

Production Traceability and Lot Genealogy is a Python-based manufacturing traceability system. It tracks raw material lots, production orders, material consumption, finished goods, serial numbers, and shipments.

The system maintains genealogy relationships between materials and finished products, allowing users to trace products forward and backward through the manufacturing process.

## 2. Project Objectives

- Maintain manufacturing lot information.
- Support lot splitting and merging.
- Track material consumption during production.
- Manage production orders and completion.
- Generate and manage serial numbers.
- Maintain lot genealogy relationships.
- Perform forward and backward traceability.
- Identify affected products and shipments during a recall.

## 3. Project Structure

```text
capstone_project/
│
├── configuration/       # Application configuration
├── holds/               # Hold management
├── lots/                # Lot creation, splitting, and merging
├── production/          # Production orders and consumption
├── serials/             # Serial number management
├── shipments/           # Shipment management
├── trace/               # Forward, backward, and recall tracing
├── tests/               # Automated test cases
│
├── database.py          # Database setup
├── README.md            # Project documentation
└── .gitignore           # Git ignored files
```

## 4. Technologies Used

- Python
- SQLAlchemy
- Pytest
- Git
- GitHub

## 5. Implemented Features

### Lot Management
- Lot management
- Lot splitting
- Lot merging

### Production Management
- Production order management
- Material consumption tracking
- Production completion
- Finished lot creation

### Serial Number Management
- Serial number management
- Check digit validation

### Traceability
- Forward traceability
- Backward traceability
- Recursive lot genealogy traversal
- Recall scope identification
- Affected serial and shipment identification
- In-stock quantity calculation

## 6. Testing

The project uses Pytest for automated testing.

Run all tests using:

```bash
py -m pytest -v
```

Run a specific test file using:

```bash
py -m pytest tests/test_forward_trace.py -v
```

## 7. Current Status

Core lot management, production operations, serial number validation, and traceability modules have been implemented.

Automated tests have been executed successfully, including recursive forward and backward trace tests.

Further integration testing and final validation can be performed before deployment.

## 8. Future Improvements

- Develop REST API endpoints.
- Add synthetic manufacturing datasets.
- Improve hold management.
- Add more integration and edge-case tests.
- Improve reporting and recall documentation.
