 
USE library_practice;
 
ALTER TABLE books ADD publisher VARCHAR(100);

DESCRIBE books;
 
ALTER TABLE books MODIFY title VARCHAR(250);

DESCRIBE books; 
ALTER TABLE books DROP COLUMN publisher;

DESCRIBE books;
 
CREATE INDEX idx_author_id ON books(author_id);
CREATE INDEX idx_book_title ON books(title);
 
SHOW INDEX FROM books; 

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
 