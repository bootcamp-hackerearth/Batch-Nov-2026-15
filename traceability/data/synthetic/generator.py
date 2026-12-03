
import argparse
import csv
import json
import random

from datetime import date, datetime, timedelta, timezone
from pathlib import Path


SEED = 42
START_DATE = date(2026, 1, 1)
DATA_MONTHS = 12

COMPONENT_ITEMS = [
    f"COMP-{i:02d}" for i in range(1, 11)
]

FINISHED_PRODUCTS = [
    f"PROD-{i:02d}" for i in range(1, 4)
]


def write_csv(path, fieldnames, rows):
    """Write records to a CSV file."""

    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def random_date(rng):
    """Generate a deterministic date within the data period."""

    start = datetime(2026, 1, 1, tzinfo=timezone.utc)
    end = datetime(2026, 12, 31, tzinfo=timezone.utc)

    seconds = int((end - start).total_seconds())

    return start + timedelta(
        seconds=rng.randint(0, seconds)
    )


def create_items():
    """Create 10 component items and 3 finished products."""

    items = []

    for item_id in COMPONENT_ITEMS:
        items.append({
            "item_id": item_id,
            "item_type": "COMPONENT"
        })

    for item_id in FINISHED_PRODUCTS:
        items.append({
            "item_id": item_id,
            "item_type": "FINISHED_PRODUCT"
        })

    return items


def create_scenarios():
    """
    Create five known scenarios for testing.

    T-04: Backward trace
    T-05: Forward trace
    T-06: Recall scope
    T-01: Valid split
    T-02: Invalid split
    """

    return {
        "T-04": {
            "description": "Backward trace",
            "serial": "S1",
            "production_order": "PO1",
            "component_lots": ["A", "B"],
            "expected": {
                "production_orders": ["PO1"],
                "component_lots": ["A", "B"]
            }
        },

        "T-05": {
            "description": "Forward trace",
            "component_lot": "A",
            "production_order": "PO1",
            "serials": ["S1", "S2"],
            "shipments": {
                "S1": "C1",
                "S2": "C2"
            },
            "expected": {
                "production_orders": ["PO1"],
                "serials": ["S1", "S2"],
                "customers": ["C1", "C2"]
            }
        },

        "T-06": {
            "description": "Recall scope",
            "affected_lot": "A",
            "unrelated_lot": "C",
            "unrelated_production_order": "PO2",
            "unrelated_serial": "S9",
            "unrelated_customer": "C3",
            "expected": {
                "exclude_serials": ["S9"],
                "exclude_customers": ["C3"]
            }
        },

        "T-01": {
            "description": "Valid lot split",
            "parent_quantity": 100,
            "child_quantities": [60, 40],
            "expected": "ACCEPTED"
        },

        "T-02": {
            "description": "Invalid lot split",
            "parent_quantity": 100,
            "child_quantities": [60, 50],
            "expected": "REJECTED"
        }
    }


def generate_dataset(output_dir, link_count=1000):
    """
    Generate reproducible synthetic manufacturing data.

    Creates:
        items.csv
        lots.csv
        genealogy_links.csv
        scenarios.json

    The genealogy links are generated in streaming
    fashion to avoid storing one million records in memory.
    """

    rng = random.Random(SEED)

    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    # 1. Generate item master data.
    items = create_items()

    write_csv(
        output_dir / "items.csv",
        ["item_id", "item_type"],
        items
    )

    # 2. Create 10 root component lots.
    base_quantity = link_count // len(COMPONENT_ITEMS)
    remainder = link_count % len(COMPONENT_ITEMS)

    root_lots = []

    for index, item_id in enumerate(COMPONENT_ITEMS):

        quantity = base_quantity + (
            1 if index < remainder else 0
        )

        root_lots.append({
            "lot_id": f"ROOT-{index + 1:02d}",
            "item_id": item_id,
            "lot_number": f"ROOT-LOT-{index + 1:02d}",
            "quantity": quantity,
            "unit": "KG",
            "received_at": "2026-01-01T00:00:00+00:00",
            "supplier_id": f"SUP-{index + 1:02d}",
            "supplier_lot_no": f"SUP-LOT-{index + 1:02d}",
            "status": "available"
        })

    lot_fields = [
        "lot_id",
        "item_id",
        "lot_number",
        "quantity",
        "unit",
        "received_at",
        "supplier_id",
        "supplier_lot_no",
        "status"
    ]

    link_fields = [
        "parent_lot_id",
        "child_lot_id",
        "operation",
        "quantity"
    ]

    # 3. Generate child lots and genealogy links.
    # Records are written progressively to save memory.
    with (
        open(
            output_dir / "lots.csv",
            "w",
            newline="",
            encoding="utf-8"
        ) as lot_file,
        open(
            output_dir / "genealogy_links.csv",
            "w",
            newline="",
            encoding="utf-8"
        ) as link_file
    ):

        lot_writer = csv.DictWriter(
            lot_file, fieldnames=lot_fields
        )

        link_writer = csv.DictWriter(
            link_file, fieldnames=link_fields
        )

        lot_writer.writeheader()
        link_writer.writeheader()

        lot_writer.writerows(root_lots)

        for number in range(1, link_count + 1):

            root_index = (
                (number - 1) // base_quantity
                if base_quantity > 0
                else 0
            )

            # Correctly distribute links across all root lots.
            root_index = min(
                ((number - 1) * len(root_lots)) // link_count,
                len(root_lots) - 1
            )

            parent = root_lots[root_index]

            child_id = f"CHILD-{number:07d}"

            child_lot = {
                "lot_id": child_id,
                "item_id": parent["item_id"],
                "lot_number": f"LOT-{number:07d}",
                "quantity": 1,
                "unit": "KG",
                "received_at": random_date(rng).isoformat(),
                "supplier_id": parent["supplier_id"],
                "supplier_lot_no": parent["supplier_lot_no"],
                "status": "consumed"
            }

            genealogy_link = {
                "parent_lot_id": parent["lot_id"],
                "child_lot_id": child_id,
                "operation": "SPLIT",
                "quantity": 1
            }

            lot_writer.writerow(child_lot)
            link_writer.writerow(genealogy_link)

    # 4. Save the five known test scenarios.
    with open(
        output_dir / "scenarios.json",
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            create_scenarios(),
            file,
            indent=4
        )

    print("Synthetic dataset generated successfully!")
    print("Random seed:", SEED)
    print("Component items:", len(COMPONENT_ITEMS))
    print("Finished products:", len(FINISHED_PRODUCTS))
    print("Genealogy links:", link_count)
    print("Data period:", DATA_MONTHS, "months")
    print("Output directory:", output_dir)


if __name__ == "__main__":

    parser = argparse.ArgumentParser(
        description="MFG-CP-03 synthetic data generator"
    )

    parser.add_argument(
        "--links",
        type=int,
        default=1000,
        help="Number of genealogy links to generate"
    )

    parser.add_argument(
        "--output",
        default="data/synthetic/generated",
        help="Output directory"
    )

    args = parser.parse_args()

    if args.links < 10:
        parser.error("At least 10 genealogy links are required")

    generate_dataset(args.output, args.links)
