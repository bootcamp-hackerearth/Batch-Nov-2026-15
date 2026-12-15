 
USE library_practice;
 
DROP TABLE IF EXISTS books;
 
CREATE TABLE books (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    published_year INT NOT NULL,
    isbn VARCHAR(20) UNIQUE NOT NULL,
    author_id INT,
    status VARCHAR(20) DEFAULT 'unrated',

    CONSTRAINT chk_published_year
    CHECK (published_year BETWEEN 1450 AND 2100)
);
 
DESCRIBE books;
 