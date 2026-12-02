
# MFG-CP-03 — Production Traceability & Lot Genealogy

## 1. Project Overview

MFG-CP-03 is a production traceability and lot genealogy system designed for manufacturing shop floor execution.

The system aims to maintain links between raw material lots, production orders, finished goods, serial numbers, and customer shipments.

## 2. Problem Statement

When a quality issue is discovered in a manufactured product, teams may spend days identifying which component lots were used in the affected products and where those products were shipped.

Incomplete or disconnected production records make traceability difficult and can result in unnecessarily large product recalls.

This project aims to address the problem by maintaining accurate lot and serial genealogy records and providing forward and backward traceability.

## 3. Project Objectives

- Trace finished products back to their component lots.
- Trace component lots forward to affected finished products and customers.
- Maintain production consumption and shipment records.
- Generate recall scope reports containing affected products and shipments.
- Support lot hold and release operations.

## 4. Main Features

| Feature | Description |
|---|---|
| F-01 | Lot master |
| F-02 | Serial number management |
| F-03 | Production consumption |
| F-04 | Lot splits and merges |
| F-05 | Shipment management |
| F-06 | Forward and backward traceability |
| F-07 | Recall scope |
| F-08 | Lot hold and release |

## 5. Project Structure

```text
traceability/
    lots/
    production/
    serials/
    shipments/
    trace/
    holds/
api/
tests/
data/
    synthetic/
```

## 6. Technology Stack

The Technical Design Document specifies:

- Backend: Java 21 with Spring Boot
- Python: Optimisation and analytics
- Database: PostgreSQL
- Time-series data: TimescaleDB
- Frontend: React
- Industrial connectivity: OPC UA and MQTT

## 7. Project Status

Initial repository structure and project documentation.

Implementation of individual features and automated tests will be completed in subsequent development tasks.
