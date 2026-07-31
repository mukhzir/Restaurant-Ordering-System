-- Restaurant Ordering System
-- CS4092 Final Project
-- Student: Muslim Khzir

DROP DATABASE IF EXISTS cs4092_restaurant;
CREATE DATABASE cs4092_restaurant;
USE cs4092_restaurant;

CREATE TABLE customer (
    customer_id INT AUTO_INCREMENT PRIMARY KEY,
    first_name VARCHAR(50) NOT NULL,
    last_name VARCHAR(50) NOT NULL,
    phone VARCHAR(20),
    email VARCHAR(100) UNIQUE
);

CREATE TABLE menu_item (
    item_id INT AUTO_INCREMENT PRIMARY KEY,
    item_name VARCHAR(100) NOT NULL,
    category VARCHAR(50) NOT NULL,
    price DECIMAL(8, 2) NOT NULL,
    available BOOLEAN NOT NULL DEFAULT TRUE,
    CHECK (price >= 0)
);

CREATE TABLE customer_order (
    order_id INT AUTO_INCREMENT PRIMARY KEY,
    customer_id INT NOT NULL,
    order_date DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    total_amount DECIMAL(10, 2) NOT NULL,
    FOREIGN KEY (customer_id) REFERENCES customer(customer_id),
    CHECK (total_amount >= 0)
);

CREATE TABLE order_item (
    order_id INT NOT NULL,
    item_id INT NOT NULL,
    quantity INT NOT NULL,
    price_at_order DECIMAL(8, 2) NOT NULL,
    PRIMARY KEY (order_id, item_id),
    FOREIGN KEY (order_id) REFERENCES customer_order(order_id) ON DELETE CASCADE,
    FOREIGN KEY (item_id) REFERENCES menu_item(item_id),
    CHECK (quantity > 0),
    CHECK (price_at_order >= 0)
);

INSERT INTO customer (first_name, last_name, phone, email) VALUES
('Adam', 'Hassan', '513-555-0101', 'adam.hassan@example.com'),
('Sara', 'Ali', '513-555-0102', 'sara.ali@example.com'),
('Omar', 'Ahmed', '513-555-0103', 'omar.ahmed@example.com');

INSERT INTO menu_item (item_name, category, price, available) VALUES
('Chicken Shawarma', 'Entree', 10.99, TRUE),
('Beef Burger', 'Entree', 11.49, TRUE),
('Falafel Plate', 'Entree', 9.49, TRUE),
('French Fries', 'Side', 3.99, TRUE),
('Hummus', 'Side', 5.49, TRUE),
('Baklava', 'Dessert', 4.25, TRUE),
('Soft Drink', 'Drink', 2.49, TRUE),
('Lentil Soup', 'Soup', 5.99, FALSE);

INSERT INTO customer_order (customer_id, order_date, total_amount) VALUES
(1, '2026-07-20 12:30:00', 18.97),
(2, '2026-07-21 18:15:00', 18.72),
(1, '2026-07-23 13:05:00', 15.74);

INSERT INTO order_item (order_id, item_id, quantity, price_at_order) VALUES
(1, 1, 1, 10.99),
(1, 4, 2, 3.99),
(2, 3, 1, 9.49),
(2, 6, 1, 4.25),
(2, 7, 2, 2.49),
(3, 2, 1, 11.49),
(3, 6, 1, 4.25);
