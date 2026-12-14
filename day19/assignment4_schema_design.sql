-- Day 19 - Assignment 4
USE library_practice;

-- 1. Add a column
ALTER TABLE books ADD publisher VARCHAR(100);

DESCRIBE books;

-- 2. Modify an existing column
ALTER TABLE books MODIFY title VARCHAR(250);

DESCRIBE books;

-- 3. Drop the added column
ALTER TABLE books DROP COLUMN publisher;

DESCRIBE books;

-- 4. Create indexes
CREATE INDEX idx_author_id ON books(author_id);
CREATE INDEX idx_book_title ON books(title);

-- Display indexes
SHOW INDEX FROM books;

-- Gym Management Database

CREATE DATABASE IF NOT EXISTS gym_practice;
USE gym_practice;

CREATE TABLE members (
    member_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL
);

CREATE TABLE trainers (
    trainer_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    specialization VARCHAR(100)
);

CREATE TABLE class_bookings (
    booking_id INT AUTO_INCREMENT PRIMARY KEY,
    member_id INT NOT NULL,
    trainer_id INT NOT NULL,
    class_name VARCHAR(100) NOT NULL,
    class_datetime DATETIME NOT NULL,

    FOREIGN KEY (member_id) REFERENCES members(member_id)
    ON DELETE RESTRICT,

    FOREIGN KEY (trainer_id) REFERENCES trainers(trainer_id)
    ON DELETE RESTRICT,

    UNIQUE (member_id, trainer_id, class_datetime)
);

CREATE INDEX idx_class_datetime
ON class_bookings(class_datetime);

-- Design note:
-- Each table has its own primary key.
-- Foreign keys connect bookings with members and trainers.
-- RESTRICT prevents deleting members or trainers who have bookings.
-- UNIQUE prevents duplicate bookings for the same member,
-- trainer and date/time.

/*
REFLECTION:

The gym database uses separate primary keys for members,
trainers and bookings. Foreign keys maintain relationships.

The most important ON DELETE decision is RESTRICT because
booking records should not be lost when a member or trainer
is deleted. This is similar to protecting trainee records
in the training management system.
*/