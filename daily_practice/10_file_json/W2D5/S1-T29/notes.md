# S1-T29 — File & JSON Handling Lab Notes

- **`text_files.py`:** Uses `with open()` in `"w"`, `"a"`, and `"r"` modes with `encoding="utf-8"` so files always close cleanly.
- **`pathlib_demo.py`:** Uses `Path.write_text()` and `Path.read_text()` along with `.name`, `.suffix`, and `.exists()`.
- **`csv_report.py`:** Exports and reads structured lot rows using `csv.DictWriter` and `csv.DictReader` with `newline=""`.
- **`json_file.py`:** Saves and reloads formatted JSON files on disk via `json.dump(..., indent=2)` and `json.load()`.
- **`json_string.py`:** Serializes and parses JSON strings in memory using `json.dumps()` and `json.loads()`.