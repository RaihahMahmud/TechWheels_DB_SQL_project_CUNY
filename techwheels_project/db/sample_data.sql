-- ============================================================
-- TechWheels – Sample Data (INSERT Statements)
-- ============================================================

-- MEMBERS
INSERT INTO MEMBER (cuny_id, first_name, middle_name, last_name, email, phone, address, license_number, license_expiry, membership_type, status) VALUES
('10482910', 'Toni',   NULL,    'Russo',     'TONI.RUSSO42@login.cuny.edu',       '+1 (357) 694-5384', '142-10 Roosevelt Ave, NY',   'DL83921', '06/01/2027', 'Basic',         'Active'),
('29481023', 'Eliana', 'M',     'Silva',     'ELIANA.SILVA17@login.cuny.edu',     '+1 (212) 843-8712', '890 Grand Concourse, NY',    'DL44102', '09/15/2026', 'Premium',       'Active'),
('83920192', 'Jamie',  NULL,    'Connor',    'JAMIE.CONNOR55@login.cuny.edu',     '+1 (718) 492-9013', '210 Atlantic Ave, NY',       'DL59203', '12/01/2025', 'Faculty/Staff', 'Active'),
('48201938', 'Olivia', 'R',     'Bennett',   'OLIVIA.BENNETT91@login.cuny.edu',   '+1 (917) 621-3344', '135-20 39th Ave, NY',        'DL10444', '03/20/2026', 'Basic',         'Suspended'),
('50291847', 'Hannah', NULL,    'Kim',       'HANNAH.KIM23@login.cuny.edu',       '+1 (347) 819-6675', '45 Malcolm X Blvd, NY',      'DL99005', '01/10/2027', 'Premium',       'Active'),
('19384726', 'Tahsin', NULL,    'Noor',      'TAHSIN.NOOR88@login.cuny.edu',      '+1 (646) 382-1126', '710 Brighton Beach Ave, NY', 'DL33006', '05/30/2028', 'Basic',         'Active'),
('68291034', 'Anika',  'F',     'Rahman',    'ANIKA.RAHMAN12@login.cuny.edu',     '+1 (212) 754-4457', '25-10 Astoria Blvd, NY',     'DL11007', '08/22/2026', 'Faculty/Staff', 'Active'),
('74829102', 'Kazi',   NULL,    'Hasan',     'KAZI.HASAN76@login.cuny.edu',       '+1 (718) 923-8898', '118 Richmond Terrace, NY',   'DL22008', '11/05/2027', 'Basic',         'Inactive'),
('38475610', 'Nusrat', 'Jahan', 'Chowdhury', 'NUSRAT.CHOWDHURY34@login.cuny.edu', '+1 (917) 412-5509', '3400 Broadway, NY',          'DL77009', '04/18/2026', 'Premium',       'Active'),
('92837465', 'Aarav',  NULL,    'Patel',     'AARAV.PATEL99@login.cuny.edu',      '+1 (347) 501-2210', '150 E 125th St, NY',         'DL66010', '07/25/2025', 'Basic',         'Active');

-- MEMBERSHIP_CARD
INSERT INTO MEMBERSHIP_CARD (member_id, issue_date, expiration_date) VALUES
(1,  '01/15/2023', '01/15/2025'),
(2,  '03/20/2023', '03/20/2025'),
(3,  '09/01/2022', '09/01/2024'),
(4,  '06/10/2023', '06/10/2025'),
(5,  '01/05/2024', '01/05/2026'),
(6,  '02/14/2024', '02/14/2026'),
(7,  '08/30/2022', '08/30/2024'),
(8,  '11/01/2023', '11/01/2025'),
(9,  '03/18/2024', '03/18/2026'),
(10, '07/22/2023', '07/22/2025');

-- HUBS (Updated to reflect realistic NYC/CUNY locations)
INSERT INTO HUB (name, address, gps_lat, gps_lng, total_spots, available_spots, operating_hours, has_charging) VALUES
('Queens College Main Hub',   '65-30 Kissena Blvd, Queens, NY',    40.7360, -73.8160, 30, 18, '6AM-10PM', 1),
('Hunter College West Plaza', '695 Park Ave, New York, NY',        40.7685, -73.9646, 25, 12, '7AM-9PM',  0),
('CCNY Grove School Lot',     '160 Convent Ave, New York, NY',     40.8200, -73.9490, 20, 8,  '6AM-11PM', 1),
('Brooklyn College Quad',     '2900 Bedford Ave, Brooklyn, NY',    40.6314, -73.9525, 35, 22, '24 Hours', 0),
('Baruch Newman Library',     '151 E 25th St, New York, NY',       40.7402, -73.9833, 15, 9,  '8AM-8PM',  1),
('Lehman Apex Center',        '250 Bedford Park Blvd W, Bronx, NY',40.8733, -73.8906, 20, 15, '6AM-10PM', 0),
('John Jay Residence Hall',   '524 W 59th St, New York, NY',       40.7702, -73.9890, 25, 10, '24 Hours', 1),
('Hostos Grand Concourse',    '500 Grand Concourse, Bronx, NY',    40.8178, -73.9270, 10, 4,  '7AM-7PM',  0);

-- VEHICLES (Updated license plates and randomized mileage)
INSERT INTO VEHICLE (make, model, year, color, license_plate, vehicle_type, fuel_type, seating_cap, mileage, status, is_restricted, hub_id) VALUES
('Toyota',   'Camry',     2022, 'White',  'KJD-1294', 'Sedan',            'Gasoline', 5, 12415.60, 'Available',   0, 1),
('Honda',    'CR-V',      2021, 'Silver', 'HGT-8342', 'SUV',              'Gasoline', 5, 22340.10, 'Available',   0, 1),
('Tesla',    'Model 3',   2023, 'Black',  'EVN-9912', 'Sedan',            'Electric', 5, 8104.50,  'Checked Out', 0, 1),
('Segway',   'Ninebot',   2023, 'Red',    'SCO-0144', 'Electric Scooter', 'Electric', 1, 452.10,   'Available',   0, 2),
('Ford',     'Transit',   2020, 'Gray',   'CGV-5510', 'Cargo Van',        'Gasoline', 3, 54029.80, 'Available',   1, 2),
('Rad Power','RadRunner', 2022, 'Blue',   'BIK-0882', 'Electric Bike',    'Electric', 1, 912.00,   'Maintenance', 0, 3),
('Toyota',   'RAV4',      2022, 'White',  'HYB-2100', 'SUV',              'Hybrid',   5, 18744.20, 'Available',   0, 3),
('Honda',    'Civic',     2021, 'Red',    'PLM-4421', 'Sedan',            'Gasoline', 5, 30219.70, 'Available',   0, 4),
('Segway',   'ES4',       2023, 'Black',  'SCO-0291', 'Electric Scooter', 'Electric', 1, 203.40,   'Available',   0, 4),
('Ford',     'Explorer',  2022, 'Blue',   'FML-7729', 'SUV',              'Gasoline', 7, 15088.10, 'Available',   0, 5),
('Toyota',   'Camry',     2023, 'Gray',   'RNT-3304', 'Sedan',            'Gasoline', 5, 5210.90,  'Available',   0, 5),
('Chevy',    'Express',   2019, 'White',  'WKV-1188', 'Cargo Van',        'Gasoline', 3, 67450.00, 'Retired',     1, 6);

-- STAFF (Diversified names and formatting)
INSERT INTO STAFF (first_name, last_name, role, email, phone, hire_date) VALUES
('Darius',  'Thorne',    'Fleet Manager',    'darius.thorne@techwheels.cuny.edu',   '+1 (212) 555-8901', '03/15/2019'),
('Marisol', 'Vargas',    'Hub Attendant',    'marisol.vargas@techwheels.cuny.edu',  '+1 (718) 555-2342', '06/01/2021'),
('Desmond', 'O''Connor', 'Maintenance Tech', 'desmond.oconnor@techwheels.cuny.edu', '+1 (917) 555-6673', '09/10/2020'),
('Ying',    'Chen',      'Customer Service', 'ying.chen@techwheels.cuny.edu',       '+1 (347) 555-9984', '01/20/2022'),
('Mateo',   'Castillo',  'Hub Attendant',    'mateo.castillo@techwheels.cuny.edu',  '+1 (646) 555-1105', '08/15/2021'),
('Zayd',    'Al-Farsi',  'Maintenance Tech', 'zayd.alfarsi@techwheels.cuny.edu',    '+1 (212) 555-4436', '02/01/2023'),
('Sonia',   'Kapadia',   'Hub Attendant',    'sonia.kapadia@techwheels.cuny.edu',   '+1 (718) 555-7727', '05/10/2022');

-- STAFF_HUB assignments
INSERT INTO STAFF_HUB (employee_id, hub_id) VALUES
(1, 1),(1, 2),(1, 3),   -- Fleet manager oversees multiple hubs
(2, 1),(2, 2),          -- Marisol at Queens / Hunter
(3, 1),(3, 3),          -- Desmond maintenance at Queens / CCNY
(4, 4),(4, 5),          -- Ying CS at Brooklyn / Baruch
(5, 3),(5, 4),          -- Mateo at CCNY / Brooklyn
(6, 2),(6, 6),          -- Zayd maintenance at Hunter / Lehman
(7, 5),(7, 6);          -- Sonia at Baruch / Lehman

-- RESERVATIONS (Updated datetime strings to SQL standard for safe timestamp insertion)
INSERT INTO RESERVATION (member_id, vehicle_id, pickup_hub_id, return_hub_id, scheduled_pickup_time, scheduled_return_time, actual_pickup_time, actual_return_time, pickup_odometer, return_odometer, late_fee, status) VALUES
(1, 1, 1, 1, '2025-03-10 09:00:00', '2025-03-10 12:00:00', '2025-03-10 09:05:00', '2025-03-10 12:10:00', 12415.60, 12445.20, 0.00,  'Completed'),
(2, 2, 1, 2, '2025-03-11 10:00:00', '2025-03-11 14:00:00', '2025-03-11 10:15:00', '2025-03-11 15:30:00', 22340.10, 22368.50, 15.00, 'Late'),
(3, 7, 3, 3, '2025-03-12 08:00:00', '2025-03-13 08:00:00', '2025-03-12 08:10:00', '2025-03-13 07:50:00', 18744.20, 18812.00, 0.00,  'Completed'),
(5, 8, 4, 4, '2025-03-14 11:00:00', '2025-03-14 13:00:00', '2025-03-14 11:00:00', '2025-03-14 13:05:00', 30219.70, 30240.10, 0.00,  'Completed'),
(1, 10, 5, 1, '2025-03-15 14:00:00', '2025-03-15 17:00:00', '2025-03-15 14:10:00', '2025-03-15 18:30:00', 15088.10, 15124.90, 25.00, 'Late'),
(9, 11, 5, 5, '2025-04-01 09:00:00', '2025-04-01 11:00:00', '2025-04-01 09:00:00', '2025-04-01 11:00:00', 5210.90,  5235.40,  0.00,  'Completed'),
(2, 3, 1, NULL,'2025-04-05 08:00:00', '2025-04-05 10:00:00', '2025-04-05 08:05:00', NULL,                  8104.50,  NULL,     0.00,  'Active'),
(6, 1, 1, 1, '2025-05-01 10:00:00', '2025-05-01 12:00:00', NULL,                  NULL,                  NULL,     NULL,     0.00,  'Pending'),
(10, 9, 4, 4,'2025-05-02 09:00:00', '2025-05-02 10:00:00', NULL,                  NULL,                  NULL,     NULL,     0.00,  'Pending'),
(5, 2, 1, 2, '2025-04-20 13:00:00', '2025-04-20 18:00:00', '2025-04-20 13:00:00', '2025-04-20 20:00:00', 22368.50, 22415.00, 40.00, 'Late');

-- MAINTENANCE (Realistic mechanic log descriptions)
INSERT INTO MAINTENANCE (vehicle_id, employee_id, maintenance_date, description, cost) VALUES
(1,  3, '01/10/2025', 'Replaced synthetic oil, swapped front/rear tires, checked tread depth.',      85.00),
(2,  3, '01/15/2025', 'Installed new OEM front brake pads and resurfaced rotors.',                   230.00),
(6,  6, '02/01/2025', 'Tested 12V auxiliary battery (passed). Applied OTA firmware update v9.2.',    120.00),
(5,  3, '02/20/2025', 'Cleared OBD-II EVAP code. Topped off coolant and wiper fluid.',               150.00),
(7,  6, '03/05/2025', 'Routine hybrid battery cell balance check. Cleaned cooling fan filter.',      200.00),
(3,  3, '03/18/2025', 'Mounted and balanced two new Goodyear all-season tires on front axle.',       180.00),
(8,  6, '04/02/2025', 'Performed 30k-mile service: cabin filter, engine air filter, spark plugs.',   310.00),
(6,  6, '04/10/2025', 'Replaced faulty rear hub motor assembly under warranty (labor cost only).',   450.00),
(10, 3, '04/22/2025', 'Evacuated and recharged R-1234yf refrigerant. Replaced leaking O-ring.',      520.00),
(1,  3, '05/01/2025', 'Standard 90-day fleet visual safety and emissions inspection.',               60.00);

-- INCIDENTS (Realistic customer service/damage descriptions)
INSERT INTO INCIDENT (reservation_id, member_id, reviewed_by, description, severity, date_reported, status) VALUES
(2, 2, 1, 'Customer reported scrape on rear passenger door while parked in Brooklyn. Paint transfer visible.', 'Minor',    '03/11/2025', 'Resolved'),
(5, 1, 1, 'Attendant found 4-inch crack on passenger side windshield upon vehicle return. Debris impact.',     'Moderate', '03/15/2025', 'Under Review'),
(10,5, 1, 'Driver-side mirror casing cracked. Member claims damage was pre-existing but no photos taken.',     'Minor',    '04/20/2025', 'Open');

-- AUTHORIZATIONS
INSERT INTO AUTHORIZATION (member_id, authorization_type, completion_date, status) VALUES
(2,  'Cargo Van Training Module',       '11/01/2024', 'Active'),
(3,  'Cargo Van Training Module',       '09/15/2023', 'Active'),
(5,  'Liability Waiver – Scooter/Bike', '12/01/2024', 'Active'),
(6,  'Liability Waiver – Scooter/Bike', '01/10/2025', 'Active'),
(9,  'Liability Waiver – Scooter/Bike', '08/20/2024', 'Active'),
(10, 'Liability Waiver – Scooter/Bike', '02/15/2025', 'Active'),
(7,  'Cargo Van Training Module',       '06/01/2022', 'Expired');