-- Create the Academic database objects in local MySQL.
CREATE DATABASE IF NOT EXISTS academic_db
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE academic_db;

CREATE TABLE IF NOT EXISTS students (
  mssv VARCHAR(32) NOT NULL,
  full_name VARCHAR(255) NOT NULL,
  email VARCHAR(320) NOT NULL,
  `class` VARCHAR(100) NOT NULL,
  status VARCHAR(32) NOT NULL DEFAULT 'ACTIVE',
  updated_at DATETIME NOT NULL,
  PRIMARY KEY (mssv),
  UNIQUE KEY uq_students_email (email),
  KEY idx_students_updated_at (updated_at)
) ENGINE=InnoDB
  DEFAULT CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;
