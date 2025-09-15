@echo off
echo Setting up MySQL database for Smart Waste Management Portal...

REM Create database setup commands
echo CREATE DATABASE IF NOT EXISTS smart_waste_db; > temp_mysql_setup.sql
echo CREATE USER IF NOT EXISTS 'waste_user'@'localhost' IDENTIFIED BY 'waste_password123'; >> temp_mysql_setup.sql
echo GRANT ALL PRIVILEGES ON smart_waste_db.* TO 'waste_user'@'localhost'; >> temp_mysql_setup.sql
echo FLUSH PRIVILEGES; >> temp_mysql_setup.sql
echo SHOW DATABASES; >> temp_mysql_setup.sql

echo Please enter your MySQL root password when prompted...
mysql -u root -p < temp_mysql_setup.sql

REM Clean up temporary file
del temp_mysql_setup.sql

echo MySQL database setup completed!
echo Database: smart_waste_db
echo User: waste_user
echo Password: waste_password123
pause
