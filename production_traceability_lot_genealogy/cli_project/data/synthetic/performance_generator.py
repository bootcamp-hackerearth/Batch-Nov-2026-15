
import json
import os
from datetime import datetime, timedelta


def generate_performance_data():
    os.makedirs("data/synthetic", exist_ok=True)

    file_path = "data/synthetic/performance_links.jsonl"

    total_links = 1_000_000
    start_date = datetime(2025, 1, 1)

    print("Generating 1 million genealogy links...")

    with open(file_path, "w") as file:
        for i in range(total_links):
            link = {
                "link_id": i + 1,
                "parent_lot_id": "LOT-{:07d}".format(i),
                "child_lot_id": "LOT-{:07d}".format(i + 1),
                "created_at": (
                    start_date
                    + timedelta(
                        seconds=i * (365 * 24 * 60 * 60 // total_links)
                    )
                ).isoformat()
            }

            file.write(json.dumps(link) + "\n")

    print("Generation completed!")
    print("Total genealogy links:", total_links)
    print("Time period: 12 months")
    print("File:", file_path)


if __name__ == "__main__":
    generate_performance_data()
