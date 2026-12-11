# MFG-CP-03 JSON Persistence Layer (lots, serials, shipments, genealogy_links)
import json
from pathlib import Path

DEFAULT_STORE_PATH = Path("data/traceability_state.json")


def empty_state():
    return {
        "lots": {},
        "serials": {},
        "shipments": {},
        "genealogy_links": [],
    }


def save_state(state, filepath=DEFAULT_STORE_PATH):
    path = Path(filepath)
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2)
    return path


def load_state(filepath=DEFAULT_STORE_PATH):
    path = Path(filepath)
    if not path.exists():
        return empty_state()
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


if __name__ == "__main__":
    state = empty_state()
    state["lots"]["LOT-001"] = {"item_id": "STEEL-01", "qty": 100.0, "status": "available"}
    state["genealogy_links"].append({"type": "receipt", "child_lot_id": "LOT-001", "qty": 100.0})

    saved_path = save_state(state)
    reloaded = load_state(saved_path)
    print(f"Saved to {saved_path} | Reloaded lots:", list(reloaded["lots"].keys()))