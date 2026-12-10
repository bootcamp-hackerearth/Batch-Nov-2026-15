
USE library_practice;

SELECT * FROM books;

ALTER TABLE books
ADD COLUMN publisher VARCHAR(100);

DESCRIBE books;
SELECT * FROM books;

ALTER TABLE books
MODIFY COLUMN title VARCHAR(250) NOT NULL;

DESCRIBE books;
SELECT * FROM books;

ALTER TABLE books
ADD COLUMN remarks VARCHAR(100);

DESCRIBE books;

ALTER TABLE books
DROP COLUMN remarks;


DESCRIBE books;
SELECT * FROM books;


CREATE INDEX idx_books_author
ON books(author_id);

CREATE INDEX idx_books_year
ON books(published_year);

SHOW INDEX FROM books;

CREATE DATABASE IF NOT EXISTS gym_management;
USE gym_management;


CREATE TABLE members (
    member_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    phone VARCHAR(15) UNIQUE,
    age INT CHECK (age BETWEEN 16 AND 100),
    joined_date DATE NOT NULL
);

CREATE TABLE trainers (
    trainer_id INT PRIMARY KEY AUTO_INCREMENT,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    specialization VARCHAR(100) NOT NULL
);

CREATE TABLE class_bookings (
    booking_id INT PRIMARY KEY AUTO_INCREMENT,
    member_id INT NOT NULL,
    trainer_id INT NOT NULL,
    class_datetime DATETIME NOT NULL,
    duration_minutes INT NOT NULL
        CHECK (duration_minutes BETWEEN 15 AND 240),

   
    UNIQUE (trainer_id, class_datetime),

 
    CONSTRAINT fk_booking_member
    FOREIGN KEY (member_id)
    REFERENCES members(member_id)
    ON DELETE RESTRICT,

 
    CONSTRAINT fk_booking_trainer
    FOREIGN KEY (trainer_id)
    REFERENCES trainers(trainer_id)
    ON DELETE RESTRICT
);


CREATE INDEX idx_booking_member
ON class_bookings(member_id);

SHOW TABLES;

DESCRIBE members;
DESCRIBE trainers;
DESCRIBE class_bookings;

SHOW INDEX FROM class_bookings;
