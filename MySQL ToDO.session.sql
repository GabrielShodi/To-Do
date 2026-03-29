-- CREATE TABLE tasks (
--     id INT AUTO_INCREMENT PRIMARY KEY,
--     name VARCHAR(255) NOT NULL,
--     description TEXT,
--     status BOOLEAN DEFAULT FALSE,
--     creation_date DATETIME DEFAULT CURRENT_TIMESTAMP,
--     lastupdate DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
--     repetition ENUM('none', 'daily', 'weekly', 'monthly') DEFAULT 'none',
--     deleted BOOLEAN DEFAULT FALSE
-- );



-- ALTER TABLE tasks
-- ADD COLUMN date DATE;
-- ALTER TABLE tasks
-- DROP COLUMN data;

CREATE TABLE task_groups (
    id INT ,
    nome VARCHAR(255),
    descricao TEXT,
    status BOOLEAN,
    due_date DATE,
    deleted BOOLEAN DEFAULT FALSE
);
-- SELECT * FROM tasks;