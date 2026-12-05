# F-08 [Feature 08: Lot Hold & Release] & R-02 [Rule 02: Block Held Lots]

def place_hold(lot, reason):
    # Already-consumed lots cannot be placed on hold
    if lot["status"] == "consumed":
        raise ValueError("Rejected (422): Cannot hold an already consumed lot")
    if not reason or not reason.strip():
        raise ValueError("Rejected (422): Hold reason is required")

    lot["status"] = "hold"
    lot["hold_reason"] = reason.strip()
    return lot


def release_lot(lot, qa_approval_ref):
    # Release requires the lot to be on hold and have a quality approval code
    if lot["status"] != "hold":
        raise ValueError("Rejected (422): Lot is not currently on hold")
    if not qa_approval_ref or not qa_approval_ref.strip():
        raise ValueError("Rejected (422): Quality approval reference is required")

    lot["status"] = "released"
    lot["qa_approval_ref"] = qa_approval_ref.strip()
    return lot


if __name__ == "__main__":
    sample_lot = {"lot_id": "LOT-001", "lot_number": "BATCH-101", "status": "available"}

    place_hold(sample_lot, "Surface scratch check")
    print("After hold:", sample_lot)

    release_lot(sample_lot, "QA-PASS-2026")
    print("After release:", sample_lot)