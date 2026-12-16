USE library_practice;

-- Task 1: ALTER TABLE and indexes
ALTER TABLE books ADD COLUMN publisher VARCHAR(100) DEFAULT 'Unknown';
DESCRIBE books;

ALTER TABLE books MODIFY COLUMN title VARCHAR(255) NOT NULL;
DESCRIBE books;

ALTER TABLE books ADD COLUMN temp_notes VARCHAR(100);
DESCRIBE books;

ALTER TABLE books DROP COLUMN temp_notes;
DESCRIBE books;

SELECT id, title, publisher, author_id FROM books;

-- Index on FK for joins and author lookups
CREATE INDEX idx_books_author_id ON books(author_id);

-- Index on frequently filtered/sorted column
CREATE INDEX idx_books_published_year ON books(published_year);

-- Task 2 & Stretch: Gym Management System schema
CREATE DATABASE IF NOT EXISTS gym_management;
USE gym_management;

DROP TABLE IF EXISTS class_bookings;
DROP TABLE IF EXISTS trainers;
DROP TABLE IF EXISTS members;

CREATE TABLE members (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    phone VARCHAR(20) NOT NULL,
    membership_status VARCHAR(20) NOT NULL DEFAULT 'active'
        CHECK (membership_status IN ('active', 'paused', 'cancelled')),
    joined_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE trainers (
    id INT AUTO_INCREMENT PRIMARY KEY,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(255) NOT NULL UNIQUE,
    specialty VARCHAR(100) NOT NULL,
    hourly_rate DECIMAL(8,2) NOT NULL CHECK (hourly_rate > 0)
);

CREATE TABLE class_bookings (
    id INT AUTO_INCREMENT PRIMARY KEY,
    member_id INT NOT NULL,
    trainer_id INT NOT NULL,
    class_datetime DATETIME NOT NULL,
    status VARCHAR(20) NOT NULL DEFAULT 'booked'
        CHECK (status IN ('booked', 'completed', 'cancelled')),
    booked_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_bookings_member
        FOREIGN KEY (member_id) REFERENCES members(id)
        ON DELETE CASCADE,
    CONSTRAINT fk_bookings_trainer
        FOREIGN KEY (trainer_id) REFERENCES trainers(id)
        ON DELETE RESTRICT,
    CONSTRAINT uq_member_trainer_time UNIQUE (member_id, trainer_id, class_datetime)
);

CREATE INDEX idx_bookings_member_id ON class_bookings(member_id);
CREATE INDEX idx_bookings_trainer_datetime ON class_bookings(trainer_id, class_datetime);

/*
Design Note:
All tables use surrogate INT AUTO_INCREMENT primary keys so joins remain compact
and unaffected if contact details change. The riskiest ON DELETE decision is using
RESTRICT on trainer_id so deleting a trainer with active bookings is blocked,
while CASCADE on member_id cleans up a removed member's personal bookings.
*/

INSERT INTO members (full_name, email, phone) VALUES
    ('Rahul Verma', 'rahul@gym.com', '9876543210'),
    ('Meera Nair', 'meera@gym.com', '9876543211');

INSERT INTO trainers (full_name, email, specialty, hourly_rate) VALUES
    ('Coach Kiran', 'kiran@gym.com', 'Strength Training', 1200.00),
    ('Coach Ananya', 'ananya@gym.com', 'Yoga', 1000.00);

INSERT INTO class_bookings (member_id, trainer_id, class_datetime)
VALUES (1, 1, '2026-12-20 07:00:00');

INSERT INTO class_bookings (member_id, trainer_id, class_datetime)
VALUES (1, 1, '2026-12-21 07:00:00');

INSERT INTO class_bookings (member_id, trainer_id, class_datetime)
VALUES (2, 1, '2026-12-20 07:00:00');

-- Duplicate (member_id, trainer_id, class_datetime) test:
-- INSERT INTO class_bookings (member_id, trainer_id, class_datetime)
-- VALUES (1, 1, '2026-12-20 07:00:00');
-- ERROR 1062 (23000): Duplicate entry '1-1-2026-12-20 07:00:00' for key 'class_bookings.uq_member_trainer_time'

/*
Reflection:
Both schemas follow the same workflow: identify entities, add surrogate PKs, apply
CHECK/UNIQUE rules, then wire FKs. The hardest ON DELETE decision was trainers ->
class_bookings; asking "if a trainer quits, should upcoming classes vanish silently
or force reassignment?" made RESTRICT the clear choice.
*/