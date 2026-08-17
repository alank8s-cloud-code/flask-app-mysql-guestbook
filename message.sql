CREATE DATABASE IF NOT EXISTS messages_db;

USE messages_db;

CREATE TABLE IF NOT EXISTS messages (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    message TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

INSERT INTO messages (name, message)
VALUES
(
    'Suraj',
    'Welcome to my Flask + MySQL Docker application!'
),
(
    'DevOps',
    'This application is running using Docker Compose.'
);
