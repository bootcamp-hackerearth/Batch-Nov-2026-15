# Subqueries & Correlated Subqueries

A subquery is a query written inside another SQL query.

It is enclosed within parentheses `()` and its result is used by the outer query.

### Syntax

```sql
SELECT column_name
FROM table_name
WHERE column_name OPERATOR (
    SELECT column_name
    FROM another_table
);
```

### Example

Find employees whose salary is greater than the average salary.

```sql
SELECT emp_name, salary
FROM employees
WHERE salary >
(
    SELECT AVG(salary)
    FROM employees
);
```

### How it Works

1. Inner query executes first.
2. It returns the average salary.
3. Outer query compares each employee's salary with that value.
4. Matching rows are displayed.

---

# Types of Subqueries

## 1. Single Row Subquery

Returns only one value.

```sql
SELECT emp_name
FROM employees
WHERE dept_id =
(
    SELECT dept_id
    FROM departments
    WHERE dept_name = 'HR'
);
```

### Common Operators

- `=`
- `>`
- `<`
- `>=`
- `<=`

---

## 2. Multiple Row Subquery

Returns multiple values.

### Using IN

```sql
SELECT emp_name
FROM employees
WHERE dept_id IN
(
    SELECT dept_id
    FROM departments
);
```

### Using NOT IN

```sql
SELECT emp_name
FROM employees
WHERE dept_id NOT IN
(
    SELECT dept_id
    FROM departments
);
```

### Using ANY

```sql
SELECT emp_name
FROM employees
WHERE salary > ANY
(
    SELECT salary
    FROM employees
    WHERE dept_id = 10
);
```

### Using ALL

```sql
SELECT emp_name
FROM employees
WHERE salary > ALL
(
    SELECT salary
    FROM employees
    WHERE dept_id = 10
);
```

---

## 3. EXISTS Subquery

Checks whether the subquery returns rows.

### Example

Find departments that have employees.

```sql
SELECT dept_name
FROM departments d
WHERE EXISTS
(
    SELECT 1
    FROM employees e
    WHERE e.dept_id = d.dept_id
);
```

### Why use EXISTS?

- Efficient for checking row existence.
- Stops searching once a match is found.

---

# Correlated Subquery

A correlated subquery depends on the outer query.

It cannot run independently because it uses values from the outer query.

### Syntax

```sql
SELECT column_name
FROM table1 t1
WHERE condition (
    SELECT column_name
    FROM table2 t2
    WHERE t2.column = t1.column
);
```

---

## Example

Find employees earning more than the average salary of their department.

```sql
SELECT emp_name, salary, dept_id
FROM employees e1
WHERE salary >
(
    SELECT AVG(salary)
    FROM employees e2
    WHERE e1.dept_id = e2.dept_id
);
```

### Execution Flow

For each employee:

1. Outer query picks a row.
2. Inner query calculates department average.
3. Salary is compared with that average.
4. Matching rows are returned.

---

# Subquery vs Correlated Subquery

| Feature | Subquery | Correlated Subquery |
|----------|----------|----------|
| Executes | Once | For every outer row |
| Dependency | Independent | Depends on outer query |
| Performance | Faster | Usually slower |
| Complexity | Simple | More advanced |

---