
import json
import os
from typing import Dict, Any

FILE_PATH = "data/records.json"


def load_data() -> Dict[str, Any]:
    try:
        if not os.path.exists(FILE_PATH):
            return {
                "lots": [],
                "orders": [],
                "serials": [],
                "shipments": []
            }

        with open(FILE_PATH, "r") as file:
            return json.load(file)

    except (json.JSONDecodeError, OSError) as error:
        print("Error loading data:", error)
        return {
            "lots": [],
            "orders": [],
            "serials": [],
            "shipments": []
        }


def save_data(data: Dict[str, Any]) -> None:
    try:
        os.makedirs("data", exist_ok=True)

        with open(FILE_PATH, "w") as file:
            json.dump(data, file, indent=4)

    except OSError as error:
        print("Error saving data:", error)
