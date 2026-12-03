

### Task: Create config.py

Created `config.py` and added the required application settings as specified in Technical Design Document (TDD) Section 19:

![alt text](screenshots/settings.png)

- DATABASE_URL
- SERIAL_PREFIX_LENGTH
- RECALL_MAX_DEPTH
- TRACE_TIMEOUT_SECONDS

Configured sensitive values to be stored in `.env` instead of hardcoding them in source code.

