# S1-T32 — Iterators, Generators & HTTP Lab Notes

- **`custom_iterator.py`:** Implements `__iter__` and `__next__` to yield one batch ID at a time until `StopIteration`.
- **`generator_yield.py`:** Uses `yield` in a generator function and a `( ... for ... )` generator expression to filter available lots lazily.
- **`yield_from_tree.py`:** Delegates recursive child traversal with `yield from`, forming the pattern used in `MFG-CP-03` lot genealogy.
- **`http_client.py`:** Sends `GET` (with `params=`) and `POST` (with `json=`) requests using `timeout=5` and checks `response.status_code`.