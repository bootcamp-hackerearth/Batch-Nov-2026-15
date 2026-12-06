# W1D4 [Week 1, Day 4] — Project Serial Check-Digit Notes (`S1-T12` [Sprint 1, Task 12])

## How Loops & Strings Solve `F-02` [Feature 02: Serialization] & `R-08` [Rule 08: Serial Format]
- **Serial Format:** Every finished item gets a tag shaped like `PROD-20261202-000001-6` (`PRODUCT-YYYYMMDD-NNNNNN-C`).
- **String Splitting (`.split("-")`):** Breaks the serial tag into 4 parts (`product`, `date`, `sequence`, and `check_digit`).
- **String Validation (`.isdigit()`, `len()`):** Checks that the date has 8 digits, the sequence has 6 digits, and the check digit has 1 digit.
- **`for` Loop + Modulo (`% 10`):** Loops through every character in the first 3 parts, adds all digits together, and takes `total % 10` to verify the last check digit (`C`).
- **Test Case Covered:** `T-07` [Test Case 07] confirms that a serial with a wrong check digit is rejected (`422` [Invalid Input Error]).