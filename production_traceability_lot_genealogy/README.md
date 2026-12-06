# Production Traceability and Lot Genealogy

## Capstone Project

**Project:** MFG-CP-03 – Production Traceability & Lot Genealogy  
**Domain:** Manufacturing / Manufacturing Execution System (MES)  
**Application Type:** Command Line Interface (CLI)

---

## 1. Project Overview

The **Production Traceability & Lot Genealogy** is a Python-based Command Line Interface (CLI) application developed for manufacturing environments.

The system helps track raw material lots, production orders, serial numbers, finished goods, and shipments. It maintains relationships between materials and finished products to support backward traceability, forward traceability, and product recalls.

## 2. Project Objectives

- Maintain raw material lot information.
- Track production orders and material consumption.
- Generate and register product serial numbers.
- Manage customer shipments.
- Perform backward and forward traceability.
- Identify affected products during recalls.
- Manage quality holds and lot releases.
- Maintain production genealogy records.

## 3. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming |
| JSON | Data storage |
| Pytest | Automated testing |
| VS Code | Development environment |
| Git & GitHub | Version control |

## 4. Project Folder Structure

The project is organized into **6 main folders**.

```text
production_traceability_lot_genealogy/
│
├── main.py
├── models.py
├── records.json
├── README.md
│
├── lots/
│   └── lot_management.py
│
├── production/
│   └── production_management.py
│
├── serials/
│   └── serial_management.py
│
├── shipments/
│   └── shipment_management.py
│
├── trace/
│   └── traceability.py
│
└── tests/
    ├── test_brd.py
    ├── test_performance.py
    └── test_project.py
```

### Folder Descriptions

**1. lots/**

Handles raw material lot management, including adding, splitting, and managing lots.

**2. production/**

Handles production order creation and material consumption.

**3. serials/**

Handles serial number generation, validation, and registration.

**4. shipments/**

Handles shipment creation and product shipment records.

**5. trace/**

Handles backward traceability, forward traceability, and recall scope identification.

**6. tests/**

Contains automated test cases to verify project functionality and business requirements.

### Important Root Files

| File | Description |
|---|---|
| `main.py` | Main entry point of the CLI application |
| `models.py` | Defines application data models |
| `records.json` | Stores application records |
| `README.md` | Project documentation |

## 5. Prerequisites

Before running the project, make sure the following software is installed:

- Python 3.8 or above
- Git
- Visual Studio Code (recommended)
- Pytest

Check Python installation:

```bash
python --version
```

Check Git installation:

```bash
git --version
```

## 6. Clone and Access the Project Branch

The project is maintained in a separate development branch. Team members must switch to the project branch to access the latest code.

**Step 1: Clone the team repository**

```bash
git clone https://github.com/bootcamp-hackerearth/Batch-Nov-2026-15.git
```

**Step 2: Navigate to the cloned repository**

```bash
cd Batch-Nov-2026-15
```

**Step 3: Fetch the latest remote branches**

```bash
git fetch origin
```

**Step 4: Switch to the project development branch**

```bash
git switch --track origin/vethavarshini_pod15_sprint1
```

If the branch has already been checked out locally, use:

```bash
git switch vethavarshini_pod15_sprint1
```

**Step 5: Navigate to the project folder**

```bash
cd production_traceability_lot_genealogy
```

## 7. Installation and Setup

Install Pytest using:

```bash
python -m pip install pytest
```

## 8. How to Run the Project

Make sure you are inside the `production_traceability_lot_genealogy` project directory.

Run the main application:

```bash
python main.py
```

The CLI application displays the main menu with the following options:

1. Lot Management
2. Production Management
3. Serial Management
4. Shipment Management
5. Backward Trace
6. Forward Trace
7. Recall Scope
8. Hold / Release Lot
9. Exit

Select the required option and follow the instructions displayed in the terminal.

## 9. How to Run Test Cases

To execute all automated test cases:

```bash
python -m pytest -v
```

To execute individual test files:

**BRD test cases:**

```bash
python -m pytest tests/test_brd.py -v
```

**Performance test cases:**

```bash
python -m pytest tests/test_performance.py -v
```

**Project test cases:**

```bash
python -m pytest tests/test_project.py -v
```

Pytest displays the test execution results:

- **PASSED** – Test case executed successfully.
- **FAILED** – Test case failed.
- **SKIPPED** – Test case was skipped.

## 10. Updating the Project Branch

To get the latest changes made by the project developer:

```bash
git pull origin vethavarshini_pod15_sprint1
```

**Note:** Always ensure that you are working on the `vethavarshini_pod15_sprint1` branch before running or modifying the project.

## 11. Key Features

| Feature | Description |
|---|---|
| Lot Management | Add, split, and manage raw material lots |
| Production Management | Create orders and record material consumption |
| Serial Management | Generate and validate serial numbers |
| Shipment Management | Manage product shipments |
| Backward Traceability | Trace finished products back to source materials |
| Forward Traceability | Identify products affected by a particular lot |
| Recall Management | Identify the scope of a product recall |
| Hold / Release | Control the availability of lots |

## 12. Expected Outcome

The system provides end-to-end production traceability by maintaining relationships between raw materials, production orders, finished products, serial numbers, and shipments.

It helps manufacturing organizations investigate quality issues, identify affected products, and perform accurate product recalls.

---

**Project:** MFG-CP-03 – Production Traceability & Lot Genealogy  
**Domain:** Manufacturing / Manufacturing Execution System (MES)  
**Application Type:** Command Line Interface (CLI)