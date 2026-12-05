# W3D1 — Iterators, Generators & HTTP Revision Notes (`S1-T31`)

## 1. Iterators (`__iter__` & `__next__`)
- **Iterable vs. Iterator:** An **iterable** (`list`, `tuple`, `dict`, `str`) holds items and returns an iterator via `iter(obj)`. An **iterator** tracks position and yields one item at a time via `next(it)` until raising `StopIteration`.
- **Custom Iterator Class:** Implements `__iter__(self)` (returns `self`) and `__next__(self)` (returns the next element or raises `StopIteration`).

## 2. Generators (`yield` & Lazy Evaluation)
- **Generator Function (`yield`):** Unlike `return`, `yield` pauses the function, saves its local variables, and sends back one value at a time. It resumes from that exact line on the next `next()` call, saving memory on large or deep datasets.
- **Recursive Delegation (`yield from`):** Forwards values directly from a nested or recursive generator call (`yield from walk_tree(child)`), making multi-level tree traversal clean and readable.
- **Generator Expression:** `(x * 2 for x in nums)` creates a lazy generator using `(...)` instead of `[...]`.

## 3. HTTP Client Requests (`requests` Library)
- **Core HTTP Methods:**
  - `requests.get(url, params=...)`: Fetch data (read-only).
  - `requests.post(url, json=...)`: Create a new resource by sending a JSON body.
  - `requests.put(url, json=...)` / `requests.patch(url, json=...)`: Update an existing resource.
  - `requests.delete(url)`: Remove a resource.
- **Handling Responses:** Inspect `response.status_code` (`200` OK, `201` Created, `404` Not Found, `409` Conflict, `422` Validation Error), call `response.raise_for_status()` to catch HTTP errors, and parse payloads via `response.json()`.

## 4. Project Connection (`MFG-CP-03`)
- Powers recursive backward and forward lot genealogy traversal (`F-06`) and impacted customer recall reporting (`F-07`) inside `traceability/trace/` using `yield` and `yield from`.