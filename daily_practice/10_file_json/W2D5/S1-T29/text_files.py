# Write, append, and read a shift log using 'with open()'
from pathlib import Path

log_file = Path(__file__).with_name("shift_log.txt")

with open(log_file, "w", encoding="utf-8") as f:
    f.write("LOT-001 received: 100 kg\n")

with open(log_file, "a", encoding="utf-8") as f:
    f.write("LOT-001 released by QA\n")

with open(log_file, "r", encoding="utf-8") as f:
    print(f.read().strip())