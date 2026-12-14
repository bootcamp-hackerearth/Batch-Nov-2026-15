# SQL Aggregates & Grouping


## 1. What are SQL Aggregate Functions?

Aggregate functions perform calculations on multiple rows and return a single result.

Example: Calculating the total quantity of material lots.

```sql
SELECT SUM(quantity) FROM lot;
```

## 2. Types of Aggregate Functions

- **COUNT():** Counts the number of records.
- **SUM():** Calculates the total of numeric values.
- **AVG():** Calculates the average value.
- **MIN():** Finds the smallest value.
- **MAX():** Finds the largest value.

## 3. What is GROUP BY?

GROUP BY is used to group records that have the same value in a particular column.

Example:

```sql
SELECT item_id, SUM(quantity)
FROM lot
GROUP BY item_id;
```

This query calculates the total quantity for each item.

## 4. What is HAVING?

HAVING is used to filter grouped records based on a condition.

Example:

```sql
SELECT item_id, SUM(quantity)
FROM lot
GROUP BY item_id
HAVING SUM(quantity) > 100;
```

This query displays only items whose total quantity is greater than 100.

## 5. Difference Between WHERE and HAVING

- **WHERE:** Filters individual records before grouping.
- **HAVING:** Filters groups after grouping.

## 6. Application in MFG-CP-03

SQL Aggregates and Grouping can be used in our manufacturing traceability project to:

- Count the total number of material lots.
- Calculate the total available material quantity.
- Find the average lot quantity.
- Identify the largest and smallest lots.
- Calculate total material quantity for each item.
- Generate stock and inventory summary reports.

Example:

```sql
SELECT item_id, SUM(quantity) AS total_quantity
FROM lot
WHERE status IN ('available', 'released')
GROUP BY item_id;
```
