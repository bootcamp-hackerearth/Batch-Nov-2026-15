# Acceptance Test Automation

## Tasks Completed
- Automated T-03: Consumption on hold.
- Automated T-04: Backward trace.
- Automated T-05: Forward trace.
- Automated T-06: Recall scope.
- Automated T-07: Bad check digit.
- Created a preliminary T-08 performance test using 1,000 synthetic genealogy links.
- Configured shared pytest fixtures using `conftest.py`.
- Added pytest performance marker configuration.

## Test Execution

```powershell
python -m pytest -v
```

**Result:** 61 tests passed.

## Performance Test

```powershell
python -m pytest tests/test_performance.py -v -s
```

![alt text](image.png) - Passes output.
