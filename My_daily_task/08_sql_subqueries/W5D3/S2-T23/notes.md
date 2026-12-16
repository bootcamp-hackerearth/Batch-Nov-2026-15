# SQL Subqueries & Correlated Subqueries 

Implemented Scalar Subqueries, EXISTS, Correlated Subqueries, and Common Table Expressions (CTEs) using the library_practice database.

### 1. Scalar Subquery
- Retrieved books with ratings greater than the average rating.
- Used a subquery inside the WHERE clause.

![alt text](screenshots/image.png)

### 2. EXISTS Subquery
- Retrieved books that have at least one review.
- Used EXISTS to check the presence of related records.

![alt text](screenshots/image-1.png)

### 3. Correlated Subquery
- Retrieved the highest-rated review for each book.
- Inner query depended on values from the outer query.

![alt text](screenshots/image-2.png)

### 4. CTE (WITH Clause)
- Calculated the average rating for each book.
- Improved query readability using WITH.

![alt text](screenshots/image-3.png)

### 5. CTE (WITH Clause)
- Counted the number of reviews for each book.
- Displayed review statistics using a Common Table Expression.

![alt text](screenshots/image-4.png)

### 6. Correlated Subquery
- Retrieved books whose price is higher than the average price of books by the same author.

![alt text](screenshots/image-5.png)

### 7. EXISTS Subquery
- Retrieved authors who have written at least one book.

![alt text](screenshots/image-6.png)
