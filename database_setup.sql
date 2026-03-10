-- MySQL Database Schema and Sample Data for Mind Map Generator
-- Run this script to create the car_database and populate it with sample data

-- Create database
CREATE DATABASE IF NOT EXISTS car_database CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE car_database;

-- Drop existing tables if they exist (for fresh setup)
DROP TABLE IF EXISTS car_features;
DROP TABLE IF EXISTS car_specifications;
DROP TABLE IF EXISTS cars;
DROP TABLE IF EXISTS features;
DROP TABLE IF EXISTS specifications;
DROP TABLE IF EXISTS companies;

-- Create companies table
CREATE TABLE companies (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    country VARCHAR(50) NOT NULL,
    founded_year INT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_company_name (name)
);

-- Create cars table
CREATE TABLE cars (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    model VARCHAR(100) NOT NULL,
    year INT NOT NULL,
    price DECIMAL(10,2) NOT NULL,
    company_id INT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (company_id) REFERENCES companies(id) ON DELETE CASCADE,
    INDEX idx_car_name (name),
    INDEX idx_car_model (model),
    INDEX idx_car_year (year),
    INDEX idx_company_id (company_id)
);

-- Create features table
CREATE TABLE features (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_feature_name (name)
);

-- Create specifications table
CREATE TABLE specifications (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    unit VARCHAR(20),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_spec_name (name)
);

-- Create car_features table (many-to-many relationship)
CREATE TABLE car_features (
    car_id INT NOT NULL,
    feature_id INT NOT NULL,
    value VARCHAR(255),
    PRIMARY KEY (car_id, feature_id),
    FOREIGN KEY (car_id) REFERENCES cars(id) ON DELETE CASCADE,
    FOREIGN KEY (feature_id) REFERENCES features(id) ON DELETE CASCADE
);

-- Create car_specifications table (many-to-many relationship)
CREATE TABLE car_specifications (
    car_id INT NOT NULL,
    specification_id INT NOT NULL,
    value VARCHAR(255) NOT NULL,
    PRIMARY KEY (car_id, specification_id),
    FOREIGN KEY (car_id) REFERENCES cars(id) ON DELETE CASCADE,
    FOREIGN KEY (specification_id) REFERENCES specifications(id) ON DELETE CASCADE
);

-- Insert sample data

-- Insert companies
INSERT INTO companies (name, country, founded_year) VALUES
('Maruti Suzuki', 'India', 1981),
('Hyundai', 'South Korea', 1967),
('Tata Motors', 'India', 1945),
('Mahindra', 'India', 1945),
('Honda', 'Japan', 1948),
('Toyota', 'Japan', 1937);

-- Insert features
INSERT INTO features (name, description) VALUES
('Airbags', 'Safety airbags for driver and passengers'),
('ABS', 'Anti-lock Braking System for better braking control'),
('Power Steering', 'Electric power assisted steering'),
('Climate Control', 'Automatic climate control system'),
('Cruise Control', 'Speed maintenance system'),
('Parking Sensors', 'Reverse parking assistance'),
('Touchscreen Display', 'Infotainment touchscreen display'),
('Bluetooth Connectivity', 'Bluetooth for hands-free calling and music'),
('Alloy Wheels', 'Aluminum alloy wheels'),
('Sunroof', 'Panoramic sunroof'),
('LED Headlights', 'LED lighting system'),
('Push Button Start', 'Keyless engine start system'),
('Rear Camera', 'Backup camera for parking assistance'),
('Navigation System', 'GPS navigation system'),
('Leather Seats', 'Premium leather upholstery');

-- Insert specifications
INSERT INTO specifications (name, unit) VALUES
('Engine Capacity', 'cc'),
('Mileage', 'km/l'),
('Power', 'bhp'),
('Torque', 'Nm'),
('Length', 'mm'),
('Width', 'mm'),
('Height', 'mm'),
('Ground Clearance', 'mm'),
('Boot Space', 'liters'),
('Fuel Tank Capacity', 'liters'),
('Seating Capacity', 'persons'),
('Transmission', 'type'),
('Fuel Type', 'type'),
('Top Speed', 'km/h'),
('Acceleration 0-100', 'seconds');

-- Insert cars

-- Maruti Suzuki cars
INSERT INTO cars (name, model, year, price, company_id) VALUES
('Swift', 'ZXI+', 2023, 820000.00, 1),
('Swift', 'ZXI', 2022, 780000.00, 1),
('Alto', 'LXi', 2023, 420000.00, 1),
('Alto', 'VXi', 2022, 480000.00, 1),
('WagonR', 'ZXI', 2023, 580000.00, 1),
('WagonR', 'LXi', 2022, 520000.00, 1),
('Baleno', 'Zeta', 2023, 880000.00, 1),
('Baleno', 'Alpha', 2022, 980000.00, 1),
('Dzire', 'ZXI+', 2023, 920000.00, 1),
('Dzire', 'VXi', 2022, 820000.00, 1);

-- Hyundai cars
INSERT INTO cars (name, model, year, price, company_id) VALUES
('i20', 'Asta', 2023, 980000.00, 2),
('i20', 'Sportz', 2022, 880000.00, 2),
('Creta', 'SX', 2023, 1580000.00, 2),
('Creta', 'EX', 2022, 1380000.00, 2),
('Venue', 'SX', 2023, 920000.00, 2),
('Venue', 'S', 2022, 780000.00, 2),
('Grand i10', 'Asta', 2023, 680000.00, 2),
('Grand i10', 'Sportz', 2022, 620000.00, 2);

-- Tata Motors cars
INSERT INTO cars (name, model, year, price, company_id) VALUES
('Nexon', 'XZ+', 2023, 1280000.00, 3),
('Nexon', 'XM', 2022, 1080000.00, 3),
('Tiago', 'XZ+', 2023, 620000.00, 3),
('Tiago', 'XT', 2022, 580000.00, 3),
('Harrier', 'XZ+', 2023, 2080000.00, 3),
('Harrier', 'XM', 2022, 1780000.00, 3),
('Safari', 'XZ+', 2023, 2480000.00, 3),
('Safari', 'XT', 2022, 2180000.00, 3);

-- Honda cars
INSERT INTO cars (name, model, year, price, company_id) VALUES
('City', 'V', 2023, 1180000.00, 5),
('City', 'ZX', 2022, 1380000.00, 5),
('Amaze', 'VX', 2023, 880000.00, 5),
('Amaze', 'S', 2022, 780000.00, 5),
('Jazz', 'VX', 2023, 980000.00, 5),
('Jazz', 'V', 2022, 880000.00, 5);

-- Insert car features (sample data for first few cars)

-- Maruti Swift 2023 features
INSERT INTO car_features (car_id, feature_id, value) VALUES
(1, 1, 'Dual Airbags'),
(1, 2, 'ABS with EBD'),
(1, 3, 'Electric Power Steering'),
(1, 4, 'Manual AC'),
(1, 7, '7-inch Touchscreen'),
(1, 8, 'Bluetooth and USB'),
(1, 9, 'Steel Wheels'),
(1, 11, 'Halogen Headlights'),
(1, 12, 'Remote Keyless Entry');

-- Maruti Swift 2022 features
INSERT INTO car_features (car_id, feature_id, value) VALUES
(2, 1, 'Dual Airbags'),
(2, 2, 'ABS with EBD'),
(2, 3, 'Electric Power Steering'),
(2, 7, '7-inch Touchscreen'),
(2, 8, 'Bluetooth and USB'),
(2, 9, 'Steel Wheels');

-- Maruti Alto 2023 features
INSERT INTO car_features (car_id, feature_id, value) VALUES
(3, 1, 'Driver Airbag'),
(3, 2, 'ABS with EBD'),
(3, 3, 'Electric Power Steering'),
(3, 8, 'Bluetooth'),
(3, 9, 'Steel Wheels');

-- Hyundai i20 2023 features
INSERT INTO car_features (car_id, feature_id, value) VALUES
(11, 1, '6 Airbags'),
(11, 2, 'ABS with EBD'),
(11, 3, 'Electric Power Steering'),
(11, 4, 'Automatic Climate Control'),
(11, 5, 'Cruise Control'),
(11, 6, 'Rear Parking Sensors'),
(11, 7, '10-inch Touchscreen'),
(11, 8, 'Bluetooth Connectivity'),
(11, 9, 'Diamond Cut Alloy Wheels'),
(11, 10, 'Sunroof'),
(11, 11, 'LED Projector Headlights'),
(11, 12, 'Push Button Start'),
(11, 13, 'Rear Camera'),
(11, 14, 'Apple CarPlay/Android Auto');

-- Hyundai Creta 2023 features
INSERT INTO car_features (car_id, feature_id, value) VALUES
(13, 1, '6 Airbags'),
(11, 2, 'ABS with EBD'),
(13, 3, 'Electric Power Steering'),
(13, 4, 'Automatic Climate Control'),
(13, 5, 'Cruise Control'),
(13, 6, 'Front and Rear Parking Sensors'),
(13, 7, '10-inch Touchscreen'),
(13, 8, 'Bluetooth Connectivity'),
(13, 9, 'Diamond Cut Alloy Wheels'),
(13, 10, 'Panoramic Sunroof'),
(13, 11, 'LED Headlights'),
(13, 12, 'Push Button Start'),
(13, 13, '360-degree Camera'),
(13, 14, 'Navigation System');

-- Tata Nexon 2023 features
INSERT INTO car_features (car_id, feature_id, value) VALUES
(19, 1, 'Dual Airbags'),
(19, 2, 'ABS with EBD'),
(19, 3, 'Electric Power Steering'),
(19, 4, 'Automatic Climate Control'),
(19, 6, 'Rear Parking Sensors'),
(19, 7, '7-inch Touchscreen'),
(19, 8, 'Bluetooth Connectivity'),
(19, 9, 'Steel Wheels'),
(19, 11, 'LED Headlights'),
(19, 12, 'Push Button Start'),
(19, 13, 'Rear Camera');

-- Honda City 2023 features
INSERT INTO car_features (car_id, feature_id, value) VALUES
(27, 1, '6 Airbags'),
(27, 2, 'ABS with EBD'),
(27, 3, 'Electric Power Steering'),
(27, 4, 'Automatic Climate Control'),
(27, 5, 'Cruise Control'),
(27, 6, 'Rear Parking Sensors'),
(27, 7, '8-inch Touchscreen'),
(27, 8, 'Bluetooth Connectivity'),
(27, 9, 'Alloy Wheels'),
(27, 11, 'LED Headlights'),
(27, 12, 'Push Button Start'),
(27, 13, 'Rear Camera'),
(27, 15, 'Leather Seats');

-- Insert car specifications (sample data)

-- Maruti Swift 2023 specifications
INSERT INTO car_specifications (car_id, specification_id, value) VALUES
(1, 1, '1197'),
(1, 2, '21.79'),
(1, 3, '82'),
(1, 4, '112'),
(1, 5, '3840'),
(1, 6, '1735'),
(1, 7, '1530'),
(1, 8, '180'),
(1, 9, '268'),
(1, 10, '37'),
(1, 11, '5'),
(1, 12, 'Manual'),
(1, 13, 'Petrol'),
(1, 14, '165'),
(1, 15, '12.4');

-- Maruti Alto 2023 specifications
INSERT INTO car_specifications (car_id, specification_id, value) VALUES
(3, 1, '998'),
(3, 2, '22.05'),
(3, 3, '67'),
(3, 4, '89'),
(3, 5, '3530'),
(3, 6, '1490'),
(3, 7, '1520'),
(3, 8, '160'),
(3, 9, '177'),
(3, 10, '35'),
(3, 11, '5'),
(3, 12, 'Manual'),
(3, 13, 'Petrol'),
(3, 14, '135'),
(3, 15, '16.1');

-- Hyundai i20 2023 specifications
INSERT INTO car_specifications (car_id, specification_id, value) VALUES
(11, 1, '1197'),
(11, 2, '20.35'),
(11, 3, '82'),
(11, 4, '115'),
(11, 5, '3995'),
(11, 6, '1775'),
(11, 7, '1505'),
(11, 8, '170'),
(11, 9, '311'),
(11, 10, '37'),
(11, 11, '5'),
(11, 12, 'Manual'),
(11, 13, 'Petrol'),
(11, 14, '180'),
(11, 15, '11.5');

-- Hyundai Creta 2023 specifications
INSERT INTO car_specifications (car_id, specification_id, value) VALUES
(13, 1, '1497'),
(13, 2, '16.8'),
(13, 3, '113'),
(13, 4, '144'),
(13, 5, '4300'),
(13, 6, '1790'),
(13, 7, '1635'),
(13, 8, '200'),
(13, 9, '433'),
(13, 10, '50'),
(13, 11, '5'),
(13, 12, 'Manual'),
(13, 13, 'Petrol'),
(13, 14, '180'),
(13, 15, '11.2');

-- Tata Nexon 2023 specifications
INSERT INTO car_specifications (car_id, specification_id, value) VALUES
(19, 1, '1497'),
(19, 2, '17.57'),
(19, 3, '118'),
(19, 4, '170'),
(19, 5, '3995'),
(19, 6, '1805'),
(19, 7, '1620'),
(19, 8, '209'),
(19, 9, '350'),
(19, 10, '44'),
(19, 11, '5'),
(19, 12, 'Manual'),
(19, 13, 'Petrol'),
(19, 14, '180'),
(19, 15, '10.5');

-- Honda City 2023 specifications
INSERT INTO car_specifications (car_id, specification_id, value) VALUES
(27, 1, '1498'),
(27, 2, '18.4'),
(27, 3, '119'),
(27, 4, '145'),
(27, 5, '4442'),
(27, 6, '1748'),
(27, 7, '1489'),
(27, 8, '165'),
(27, 9, '506'),
(27, 10, '40'),
(27, 11, '5'),
(27, 12, 'Manual'),
(27, 13, 'Petrol'),
(27, 14, '180'),
(27, 15, '10.1');

-- Create views for easier querying
CREATE VIEW car_details AS
SELECT 
    c.id,
    c.name,
    c.model,
    c.year,
    c.price,
    comp.name as company_name,
    comp.country as company_country,
    comp.founded_year as company_founded
FROM cars c
JOIN companies comp ON c.company_id = comp.id;

CREATE VIEW car_summary AS
SELECT 
    c.id,
    c.name,
    c.model,
    c.year,
    c.price,
    comp.name as company_name,
    COUNT(cf.feature_id) as feature_count,
    COUNT(cs.specification_id) as specification_count
FROM cars c
JOIN companies comp ON c.company_id = comp.id
LEFT JOIN car_features cf ON c.id = cf.car_id
LEFT JOIN car_specifications cs ON c.id = cs.car_id
GROUP BY c.id, c.name, c.model, c.year, c.price, comp.name;

-- Display summary of inserted data
SELECT 'Database setup completed!' as status;
SELECT CONCAT('Companies: ', COUNT(*)) as summary FROM companies;
SELECT CONCAT('Cars: ', COUNT(*)) as summary FROM cars;
SELECT CONCAT('Features: ', COUNT(*)) as summary FROM features;
SELECT CONCAT('Specifications: ', COUNT(*)) as summary FROM specifications;
SELECT CONCAT('Car Features: ', COUNT(*)) as summary FROM car_features;
SELECT CONCAT('Car Specifications: ', COUNT(*)) as summary FROM car_specifications;
