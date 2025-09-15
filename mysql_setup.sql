-- Simple MySQL setup for Smart Waste Management Portal
-- Run this in MySQL Workbench or MySQL command line

-- Create database
CREATE DATABASE IF NOT EXISTS smart_waste_db;

-- Create user (optional - you can use root for development)
CREATE USER IF NOT EXISTS 'waste_user'@'localhost' IDENTIFIED BY 'waste_password';

-- Grant permissions
GRANT ALL PRIVILEGES ON smart_waste_db.* TO 'waste_user'@'localhost';
FLUSH PRIVILEGES;

-- Use the database
USE smart_waste_db;

-- Show that database is ready
SELECT 'Database smart_waste_db created successfully!' as message;
