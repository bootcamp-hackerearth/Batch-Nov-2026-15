# SQL JOINs – Personal Learning Notes (S2-T19)

## 1. What is a SQL JOIN?

A SQL JOIN is used to combine data from two or more database tables using a related column between them.

For example, in MFG-CP-03, production orders and material lots are stored in separate tables. We use JOINs to retrieve related information from both tables.

## 2. Why do we use JOINs?

- To retrieve related information from multiple tables.
- To avoid storing the same information repeatedly.
- To understand relationships between database records.
- To generate meaningful reports and traceability information.

## 3. Types of SQL JOINs

### A. INNER JOIN

Returns only the records that have matching values in both tables.

Example:
```sql
SELECT *
FROM production_order po
INNER JOIN genealogy_link gl
ON po.po_id = gl.po_id;
```

Meaning: Get production orders that have matching genealogy records.

### B. LEFT JOIN

Returns all records from the left table and matching records from the right table. If there is no match, the right-side columns contain NULL.

Example:
```sql
SELECT *
FROM production_order po
LEFT JOIN genealogy_link gl
ON po.po_id = gl.po_id;
```

Meaning: Get all production orders, including orders that do not have genealogy records.

### C. RIGHT JOIN

Returns all records from the right table and matching records from the left table. If there is no match, the left-side columns contain NULL.

Example:
```sql
SELECT *
FROM production_order po
RIGHT JOIN genealogy_link gl
ON po.po_id = gl.po_id;
```

Meaning: Get all genealogy records, including those without a matching production order.

### D. FULL OUTER JOIN

Returns all matching and non-matching records from both tables.

Note: MySQL does not directly support FULL OUTER JOIN. It can be achieved using LEFT JOIN, RIGHT JOIN and UNION.

### E. CROSS JOIN

Returns every possible combination of rows from both tables.

Example:
```sql
SELECT *
FROM production_order
CROSS JOIN lot;
```

Meaning: Every production order is combined with every lot. This can produce many rows.

## 4. Important SQL JOIN Terms

| Term | Meaning |
|---|---|
| JOIN | Combines data from multiple tables |
| ON | Specifies the matching condition |
| Primary Key | Uniquely identifies a record in a table |
| Foreign Key | Connects a record to another table |
| NULL | Represents a missing or unknown value |
| Alias | A temporary short name given to a table |

## 5. Practical Example in MFG-CP-03

In our manufacturing traceability project, a production order consumes raw-material lots.

The `production_order` table stores production order details.

The `genealogy_link` table stores relationships between production orders and consumed material lots.

The `lot` table stores material lot details.

We can use JOINs to retrieve the production order along with the consumed material lot.

```sql
SELECT
    po.po_id,
    po.item_id,
    l.lot_id,
    l.lot_number,
    gl.qty
FROM production_order po
INNER JOIN genealogy_link gl
    ON po.po_id = gl.po_id
INNER JOIN lot l
    ON gl.parent_lot_id = l.lot_id
WHERE gl.link_type = 'consume';
```

**What does this query do?**

1. Starts with the production order table.
2. Joins the genealogy link table using `po_id`.
3. Joins the lot table using `parent_lot_id` and `lot_id`.
4. Filters only consumption records.
5. Displays which material lots were consumed by each production order.

This is useful for understanding material consumption and manufacturing traceability.

## 6. Difference Between JOIN Types

| JOIN Type | Result |
|---|---|
| INNER JOIN | Only matching records |
| LEFT JOIN | All left records and matching right records |
| RIGHT JOIN | All right records and matching left records |
| FULL OUTER JOIN | All records from both tables |
| CROSS JOIN | Every possible combination | 