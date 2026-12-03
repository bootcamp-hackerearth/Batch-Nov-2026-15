# W2D5 — Project JSON Storage Notes (`S1-T30`)

## How `traceability/storage/json_store.py` Persists `MFG-CP-03` State
- **Automatic Folder Creation (`Path.parent.mkdir(parents=True, exist_ok=True)`):** Creates the `data/` directory automatically before saving so writes never fail on a fresh checkout.
- **Safe State Saving (`save_state`):** Uses `with open(path, "w", encoding="utf-8")` and `json.dump(state, f, indent=2)` to save `lots`, `serials`, `shipments`, and `genealogy_links` cleanly.
- **Fallback Loading (`load_state`):** Checks `path.exists()` first; if no save file exists yet, it returns an initialized empty state dictionary instead of crashing with `FileNotFoundError`.