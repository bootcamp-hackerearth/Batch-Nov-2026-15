# Basic string cleaning, slicing, and looping over characters
raw_tag = "  prod-2026-08  "

clean_tag = raw_tag.strip().upper()   # removes spaces -> "PROD-2026-08"
parts = clean_tag.split("-")          # splits into ["PROD", "2026", "08"]

print("Clean:", clean_tag)
print("First 4 chars:", clean_tag[:4])
print("Parts:", parts)
print("Joined back:", "_".join(parts))

# Loop through characters and add digits only
digit_sum = 0
for ch in clean_tag:
    if ch.isdigit():
        digit_sum += int(ch)          # 2 + 0 + 2 + 6 + 0 + 8 = 18

print("Sum of digits:", digit_sum)