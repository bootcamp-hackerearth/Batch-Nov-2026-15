
import json
import os
from typing import Dict, Any

FILE_PATH = "data/records.json"


def empty_data():
    return {
        "lots": [],
        "orders": [],
        "serials": [],
        "shipments": [],
        "genealogy_links": []
    }


def load_data() -> Dict[str, Any]:
    try:
        if not os.path.exists(FILE_PATH):
            return empty_data()

        with open(FILE_PATH, "r") as file:
            data = json.load(file)

        if not isinstance(data, dict):
            raise ValueError("Invalid records.json structure.")

        # Support existing JSON records
        defaults = empty_data()

        for key, value in defaults.items():
            data.setdefault(key, value)

        return data

    except (json.JSONDecodeError, OSError, ValueError) as error:
        print("Error loading data:", error)
        return empty_data()


def save_data(data: Dict[str, Any]) -> None:
    try:
        os.makedirs("data", exist_ok=True)

        with open(FILE_PATH, "w") as file:
            json.dump(data, file, indent=4)

    except OSError as error:
        print("Error saving data:", error)
