# Lot Management – Acceptance Testing

1. Implemented the POST API for releasing a lot from hold with quality approval validation.
2. Added validation to reject requests when the quality approval reference is missing.
3. Verified the missing approval reference response with **422 Unprocessable Entity**.
4. Automated acceptance tests using Pytest:
   - **T-01 – Split Sums:** Verified that the total child lot quantity equals the parent lot quantity.
   - **T-02 – Invalid Split:** Verified that an invalid split quantity is rejected.

## Test Evidence

### 1. Split Acceptance Tests
![alt text](image.png)

### 2. Missing Quality Approval Reference – 422 Response
![alt text](image-1.png)
