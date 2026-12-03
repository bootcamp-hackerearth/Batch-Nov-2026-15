# W2D5 — File & JSON Handling Revision Notes (`S1-T28`)

## 1. File Handling (`with open()` & `pathlib.Path`)
- **Context Manager (`with open(path, mode, encoding="utf-8") as f:`):** Opens a file and closes it automatically when the block ends, preventing locked or corrupted files.
- **Common File Modes:**
  - `"r"`: Read existing text (raises `FileNotFoundError` if missing).
  - `"w"`: Write text (creates the file or overwrites existing content).
  - `"a"`: Append text to the end without deleting existing lines.
- **`pathlib.Path` Helpers:**
  - Join paths cleanly across Windows and Linux using `/` (for example, `Path("data") / "lots.json"`).
  - Create folders safely with `path.parent.mkdir(parents=True, exist_ok=True)`.
  - Read or write complete small files in one step with `path.read_text(encoding="utf-8")` and `path.write_text(text, encoding="utf-8")`.
- **CSV Files (`csv` module):** Use `csv.DictReader` and `csv.DictWriter` with `newline=""` to read and export tabular rows cleanly.

## 2. JSON Serialization (`json` module)
- **Files (`json.dump` & `json.load`):**
  - `json.dump(data, file, indent=2)` writes a Python `dict` or `list` directly to a `.json` file.
  - `json.load(file)` reads a `.json` file back into Python dictionaries and lists.
- **Strings (`json.dumps` & `json.loads`):**
  - `json.dumps(data)` converts a Python object into a JSON string; `json.loads(text)` parses a JSON string back into Python objects.

## 3. Project Connection (`MFG-CP-03`)
- Persists `lots`, `serials`, `shipments`, and `genealogy_links` to `data/traceability_state.json` inside `traceability/storage/json_store.py` so records survive restarts.