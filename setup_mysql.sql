-- Smart Waste Management Portal Database Setup
-- Run this script in MySQL to create the database and user

-- Create database
CREATE DATABASE IF NOT EXISTS smart_waste_db;

-- Create user (change password for production)
CREATE USER IF NOT EXISTS 'waste_user'@'localhost' IDENTIFIED BY 'waste_password123';

-- Grant privileges
GRANT ALL PRIVILEGES ON smart_waste_db.* TO 'waste_user'@'localhost';

-- Refresh privileges
FLUSH PRIVILEGES;

-- Use the database
USE smart_waste_db;

-- Show databases to confirm
SHOW DATABASES;

-- Show current user
SELECT USER();

-- Show tables (should be empty initially)
SHOW TABLES;
