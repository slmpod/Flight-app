CREATE DATABASE IF NOT EXISTS flight_booking
    CHARACTER SET utf8mb4 COLLATE utf8mb4_persian_ci;
USE flight_booking;

CREATE TABLE IF NOT EXISTS flights (
    id              INT AUTO_INCREMENT PRIMARY KEY,
    airline         VARCHAR(50)  NOT NULL,
    flight_number   VARCHAR(20)  NOT NULL,
    origin          VARCHAR(50)  NOT NULL,
    destination     VARCHAR(50)  NOT NULL,
    flight_date     CHAR(10)     NOT NULL,          -- شمسی: 1405/08/25
    departure_time  TIME         NOT NULL,
    price           INT          NOT NULL,          -- تومان، برای هر نفر
    capacity        INT          NOT NULL,
    remaining_seats INT          NOT NULL,
    CHECK (remaining_seats >= 0 AND remaining_seats <= capacity),
    INDEX idx_search (origin, destination, flight_date)
);

CREATE TABLE IF NOT EXISTS passengers (
    id           INT AUTO_INCREMENT PRIMARY KEY,
    first_name   VARCHAR(50) NOT NULL,
    last_name    VARCHAR(50) NOT NULL,
    national_id  CHAR(10)    NOT NULL UNIQUE,
    phone        CHAR(11)    NOT NULL
);

CREATE TABLE IF NOT EXISTS reservations (
    id            INT AUTO_INCREMENT PRIMARY KEY,
    passenger_id  INT NOT NULL,
    flight_id     INT NOT NULL,
    seats         INT NOT NULL,
    total_price   INT NOT NULL,
    status        ENUM('active', 'cancelled') NOT NULL DEFAULT 'active',
    created_at    TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (passenger_id) REFERENCES passengers(id),
    FOREIGN KEY (flight_id)    REFERENCES flights(id)
);

INSERT INTO flights
    (airline, flight_number, origin, destination, flight_date,
     departure_time, price, capacity, remaining_seats)
VALUES
    ('ایران‌ایر', 'IR-701',  'تهران', 'مشهد',  '1405/08/25', '08:30:00', 2450000, 120, 120),
    ('ماهان',     'W5-1142', 'تهران', 'مشهد',  '1405/08/25', '13:15:00', 2890000, 150, 150),
    ('آسمان',     'EP-330',  'تهران', 'مشهد',  '1405/08/25', '18:45:00', 2300000,  90,   5),
    ('ایران‌ایر', 'IR-702',  'مشهد',  'تهران', '1405/08/26', '09:00:00', 2500000, 120, 120),
    ('ماهان',     'W5-2210', 'تهران', 'شیراز', '1405/08/25', '07:45:00', 2700000, 140, 140),
    ('قشم‌ایر',   'QB-510',  'تهران', 'شیراز', '1405/08/25', '16:20:00', 2550000, 100, 100),
    ('ایران‌ایر', 'IR-455',  'تهران', 'اصفهان','1405/08/27', '11:10:00', 1900000, 110, 110),
    ('کاسپین',    'RV-808',  'تهران', 'کیش',   '1405/08/27', '10:00:00', 3400000, 130, 130),
    ('آسمان',     'EP-612',  'تهران', 'تبریز', '1405/08/26', '14:30:00', 2100000,  95,  95);