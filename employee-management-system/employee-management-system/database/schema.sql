-- Employee Management System - database schema (MySQL 8 / MariaDB 10+)
-- You can run this file in MySQL Workbench, or use:  python init_db.py

CREATE DATABASE IF NOT EXISTS employee_db
    CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE employee_db;

CREATE TABLE IF NOT EXISTS departments (
    id          INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    name        VARCHAR(80)  NOT NULL UNIQUE,
    location    VARCHAR(80)  NULL,
    created_at  TIMESTAMP    NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

CREATE TABLE IF NOT EXISTS employees (
    id             INT UNSIGNED AUTO_INCREMENT PRIMARY KEY,
    first_name     VARCHAR(50)   NOT NULL,
    last_name      VARCHAR(50)   NOT NULL,
    email          VARCHAR(120)  NOT NULL UNIQUE,
    phone          VARCHAR(20)   NULL,
    job_title      VARCHAR(80)   NOT NULL,
    department_id  INT UNSIGNED  NOT NULL,
    salary         DECIMAL(10,2) NOT NULL DEFAULT 0,
    hire_date      DATE          NOT NULL,
    status         ENUM('Active', 'On leave', 'Resigned') NOT NULL DEFAULT 'Active',
    created_at     TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at     TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    CONSTRAINT fk_employee_department
        FOREIGN KEY (department_id) REFERENCES departments (id) ON DELETE RESTRICT,
    INDEX idx_employee_department (department_id),
    INDEX idx_employee_name (last_name, first_name)
) ENGINE=InnoDB;
