-- MealMate Food Delivery Management System (Kolkata)
-- 3NF Relational Database Schema

PRAGMA foreign_keys = ON;

-- 1. Restaurant Table
CREATE TABLE IF NOT EXISTS Restaurant (
    restaurant_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL UNIQUE,
    address TEXT NOT NULL,
    cuisine_type TEXT NOT NULL DEFAULT 'Indian',
    phone TEXT NOT NULL UNIQUE,
    rating REAL NOT NULL DEFAULT 4.0 CHECK (rating >= 0.0 AND rating <= 5.0),
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

-- 2. Customer Table
CREATE TABLE IF NOT EXISTS Customer (
    customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    phone TEXT NOT NULL UNIQUE,
    email TEXT UNIQUE,
    address TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);

-- 3. DeliveryPartner Table
CREATE TABLE IF NOT EXISTS DeliveryPartner (
    partner_id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    phone TEXT NOT NULL UNIQUE,
    partner_type TEXT NOT NULL CHECK (partner_type IN ('full_time', 'part_time')),
    vehicle_number TEXT NOT NULL UNIQUE,
    base_salary REAL NOT NULL DEFAULT 0.0 CHECK (base_salary >= 0.0),
    is_active INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1)),
    joined_date TEXT NOT NULL DEFAULT (date('now'))
);

-- 4. Orders Table
CREATE TABLE IF NOT EXISTS Orders (
    order_id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_code TEXT UNIQUE,
    customer_id INTEGER NOT NULL,
    restaurant_id INTEGER NOT NULL,
    order_date TEXT NOT NULL,
    total_amount REAL NOT NULL CHECK (total_amount >= 0.0),
    status TEXT NOT NULL DEFAULT 'Delivered'
        CHECK (status IN ('Pending', 'Preparing', 'Out for Delivery', 'Delivered', 'Cancelled')),
    FOREIGN KEY (customer_id) REFERENCES Customer(customer_id) ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (restaurant_id) REFERENCES Restaurant(restaurant_id) ON DELETE RESTRICT ON UPDATE CASCADE
);

-- 5. OrderItem Table
CREATE TABLE IF NOT EXISTS OrderItem (
    item_id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL,
    item_name TEXT NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity > 0),
    unit_price REAL NOT NULL CHECK (unit_price >= 0.0),
    FOREIGN KEY (order_id) REFERENCES Orders(order_id) ON DELETE CASCADE ON UPDATE CASCADE
);

-- 6. Weather Table (Supporting Table)
CREATE TABLE IF NOT EXISTS Weather (
    weather_id INTEGER PRIMARY KEY AUTOINCREMENT,
    weather_date TEXT NOT NULL,
    weather_hour INTEGER NOT NULL CHECK (weather_hour >= 0 AND weather_hour <= 23),
    temperature_c REAL NOT NULL,
    precipitation_mm REAL NOT NULL DEFAULT 0.0 CHECK (precipitation_mm >= 0.0),
    weather_condition TEXT NOT NULL,
    UNIQUE (weather_date, weather_hour)
);

-- 7. Delivery Table (Supporting Table)
CREATE TABLE IF NOT EXISTS Delivery (
    delivery_id INTEGER PRIMARY KEY AUTOINCREMENT,
    order_id INTEGER NOT NULL UNIQUE,
    partner_id INTEGER NOT NULL,
    weather_id INTEGER,
    promised_delivery_time TEXT NOT NULL,
    actual_delivery_time TEXT NOT NULL,
    delay_minutes REAL NOT NULL DEFAULT 0.0,
    is_on_time INTEGER NOT NULL CHECK (is_on_time IN (0, 1)),
    FOREIGN KEY (order_id) REFERENCES Orders(order_id) ON DELETE CASCADE ON UPDATE CASCADE,
    FOREIGN KEY (partner_id) REFERENCES DeliveryPartner(partner_id) ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (weather_id) REFERENCES Weather(weather_id) ON DELETE SET NULL ON UPDATE CASCADE
);

-- 8. PartnerPayout Table (Supporting Table)
CREATE TABLE IF NOT EXISTS PartnerPayout (
    payout_id INTEGER PRIMARY KEY AUTOINCREMENT,
    partner_id INTEGER NOT NULL,
    payout_month TEXT NOT NULL,
    total_deliveries INTEGER NOT NULL CHECK (total_deliveries >= 0),
    on_time_deliveries INTEGER NOT NULL CHECK (on_time_deliveries >= 0),
    on_time_percentage REAL NOT NULL CHECK (on_time_percentage >= 0.0 AND on_time_percentage <= 100.0),
    base_pay REAL NOT NULL CHECK (base_pay >= 0.0),
    bonus_amount REAL NOT NULL CHECK (bonus_amount >= 0.0),
    total_payout REAL NOT NULL CHECK (total_payout >= 0.0),
    calculated_at TEXT NOT NULL DEFAULT (datetime('now')),
    UNIQUE (partner_id, payout_month),
    FOREIGN KEY (partner_id) REFERENCES DeliveryPartner(partner_id) ON DELETE CASCADE ON UPDATE CASCADE
);
