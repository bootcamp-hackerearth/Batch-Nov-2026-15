# S1-T37 – Generators & the requests Library
## W3D3 – Foundation / Learning Task

## 1. Introduction to Generators

A **generator** is a special Python function or expression that produces values lazily—one item at a time—instead of computing and storing an entire list in memory at once.

Generators use the `yield` keyword instead of `return`. When `yield` is reached, Python pauses the function, saves its local variables and execution state, returns the yielded value to the caller, and resumes from that exact line on the next `next()` call.

### Why are generators used?

- Memory efficiency: processes huge files or millions of records without loading everything into RAM.
- Lazy evaluation: computes values only when requested by the consumer.
- Infinite sequences: models unbounded streams (like sensor telemetry or sequence counters).
- Clean pipelines: chains filtering and transformation steps without intermediate lists.

### Example

In a manufacturing plant generating 1 million genealogy links over 12 months, streaming records with a generator avoids high memory spikes during trace exports or synthetic dataset generation.

## 2. Basic Generator Syntax

```python
def even_numbers(limit):
    num = 0
    while num <= limit:
        yield num
        num += 2


for value in even_numbers(6):
    print(value)