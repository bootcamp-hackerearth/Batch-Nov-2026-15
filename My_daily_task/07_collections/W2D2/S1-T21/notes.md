# Backward Trace Algorithm (F-06)

Added the Backward Trace algorithm (F-06) to the Production Traceability & Lot Genealogy project structure.

### Algorithm Overview

The backward trace process starts from a serial number or lot and traces upstream through genealogy records to identify:

- Parent lots
- Related production orders
- Material lineage
- Complete traceability path

![alt text](screenshots/image.png)

### Steps

1. Start from a selected serial or lot.
2. Add the starting node to a queue.
3. Maintain a visited set to avoid duplicate processing.
4. Process each node from the queue.
5. Find genealogy links where the current node is a child.
6. Add parent lots to the queue if not already visited.
7. Record associated production orders and parent lots.
8. Continue until all reachable parent lots are processed.
9. Return the complete list of visited lots and production orders.

