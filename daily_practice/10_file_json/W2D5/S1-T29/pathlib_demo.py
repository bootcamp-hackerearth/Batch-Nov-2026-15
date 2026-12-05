# One-step file read/write and path inspection with pathlib.Path
from pathlib import Path

note_file = Path(__file__).with_name("qa_note.txt")
note_file.write_text("Batch BATCH-101 passed surface inspection.", encoding="utf-8")

print("File name:", note_file.name)
print("Extension:", note_file.suffix)
print("Exists?", note_file.exists())
print("Content:", note_file.read_text(encoding="utf-8"))