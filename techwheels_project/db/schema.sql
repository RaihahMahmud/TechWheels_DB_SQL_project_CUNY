
--Schema: 3NF Normalized



DROP TABLE IF EXISTS AUTHORIZATION;
DROP TABLE IF EXISTS INCIDENT;
DROP TABLE IF EXISTS MAINTENANCE;
DROP TABLE IF EXISTS RESERVATION;
DROP TABLE IF EXISTS MEMBERSHIP_CARD;
DROP TABLE IF EXISTS STAFF_HUB;
DROP TABLE IF EXISTS STAFF;
DROP TABLE IF EXISTS VEHICLE;
DROP TABLE IF EXISTS HUB;
DROP TABLE IF EXISTS MEMBER;

-- 1.MEMBER

CREATE TABLE MEMBER (
    member_id       INTEGER PRIMARY KEY AUTOINCREMENT,
    cuny_id         VARCHAR(20) UNIQUE NOT NULL,
    first_name      VARCHAR(50) NOT NULL,
    middle_name     VARCHAR(50),
    last_name       VARCHAR(50) NOT NULL,
    email           VARCHAR(100) UNIQUE NOT NULL,
    phone           VARCHAR(20),
    address         TEXT,
    license_number  VARCHAR(30),
    license_expiry  DATE,
    membership_type VARCHAR(20) NOT NULL CHECK(membership_type IN ('Basic','Premium','Faculty/Staff')),
    status          VARCHAR(20) NOT NULL DEFAULT 'Active' CHECK(status IN ('Active','Suspended','Inactive'))
);


-- 2. MEMBERSHIP_CARD

CREATE TABLE MEMBERSHIP_CARD (
    card_id         INTEGER PRIMARY KEY AUTOINCREMENT,
    member_id       INTEGER NOT NULL UNIQUE,
    issue_date      DATE NOT NULL,
    expiration_date DATE NOT NULL,
    FOREIGN KEY (member_id) REFERENCES MEMBER(member_id) ON DELETE CASCADE
);


-- 3. HUB

CREATE TABLE HUB (
    hub_id              INTEGER PRIMARY KEY AUTOINCREMENT,
    name                VARCHAR(100) NOT NULL,
    address             TEXT NOT NULL,
    gps_lat             DECIMAL(9,6),
    gps_lng             DECIMAL(9,6),
    total_spots         INTEGER NOT NULL,
    available_spots     INTEGER NOT NULL,
    operating_hours     VARCHAR(100),
    has_charging        BOOLEAN DEFAULT 0
);


-- 4. VEHICLE

CREATE TABLE VEHICLE (
    vehicle_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    make            VARCHAR(50) NOT NULL,
    model           VARCHAR(50) NOT NULL,
    year            INTEGER NOT NULL,
    color           VARCHAR(30),
    license_plate   VARCHAR(20) UNIQUE NOT NULL,
    vehicle_type    VARCHAR(30) NOT NULL CHECK(vehicle_type IN ('Sedan','SUV','Electric Scooter','Cargo Van','Electric Bike')),
    fuel_type       VARCHAR(20) NOT NULL CHECK(fuel_type IN ('Gasoline','Electric','Hybrid')),
    seating_cap     INTEGER,
    mileage         DECIMAL(10,2) DEFAULT 0,
    status          VARCHAR(20) NOT NULL DEFAULT 'Available' CHECK(status IN ('Available','Checked Out','Maintenance','Retired')),
    is_restricted   BOOLEAN DEFAULT 0,
    hub_id          INTEGER,
    FOREIGN KEY (hub_id) REFERENCES HUB(hub_id) ON DELETE SET NULL
);


--                   5. STAFF

CREATE TABLE STAFF (
    employee_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    first_name      VARCHAR(50) NOT NULL,
    last_name       VARCHAR(50) NOT NULL,
    role            VARCHAR(30) NOT NULL CHECK(role IN ('Fleet Manager','Hub Attendant','Maintenance Tech','Customer Service')),
    email           VARCHAR(100) UNIQUE NOT NULL,
    phone           VARCHAR(20),
    hire_date       DATE NOT NULL
);


-- 6. STAFF_HUB (Many-to-Many: Staff assigned to Hubs)

CREATE TABLE STAFF_HUB (
    employee_id INTEGER NOT NULL,
    hub_id      INTEGER NOT NULL,
    PRIMARY KEY (employee_id, hub_id),
    FOREIGN KEY (employee_id) REFERENCES STAFF(employee_id) ON DELETE CASCADE,
    FOREIGN KEY (hub_id) REFERENCES HUB(hub_id) ON DELETE CASCADE
);


-- 7. RESERVATION
CREATE TABLE RESERVATION (
    reservation_id          INTEGER PRIMARY KEY AUTOINCREMENT,
    member_id               INTEGER NOT NULL,
    vehicle_id              INTEGER NOT NULL,
    pickup_hub_id           INTEGER NOT NULL,
    return_hub_id           INTEGER,
    scheduled_pickup_time   DATETIME NOT NULL,
    scheduled_return_time   DATETIME NOT NULL,
    actual_pickup_time      DATETIME,
    actual_return_time      DATETIME,
    pickup_odometer         DECIMAL(10,2),
    return_odometer         DECIMAL(10,2),
    late_fee                DECIMAL(8,2) DEFAULT 0.00,
    status                  VARCHAR(20) NOT NULL DEFAULT 'Pending'
                            CHECK(status IN ('Pending','Active','Completed','Cancelled','Late')),
    FOREIGN KEY (member_id)     REFERENCES MEMBER(member_id) ON DELETE CASCADE,
    FOREIGN KEY (vehicle_id)    REFERENCES VEHICLE(vehicle_id),
    FOREIGN KEY (pickup_hub_id) REFERENCES HUB(hub_id),
    FOREIGN KEY (return_hub_id) REFERENCES HUB(hub_id)
);


-- 8. MAINTENANCE

CREATE TABLE MAINTENANCE (
    maintenance_id      INTEGER PRIMARY KEY AUTOINCREMENT,
    vehicle_id          INTEGER NOT NULL,
    employee_id         INTEGER NOT NULL,
    maintenance_date    DATE NOT NULL,
    description         TEXT NOT NULL,
    cost                DECIMAL(10,2) NOT NULL DEFAULT 0.00,
    FOREIGN KEY (vehicle_id)  REFERENCES VEHICLE(vehicle_id),
    FOREIGN KEY (employee_id) REFERENCES STAFF(employee_id)
);


-- 9. INCIDENT

CREATE TABLE INCIDENT (
    incident_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    reservation_id  INTEGER NOT NULL,
    member_id       INTEGER NOT NULL,
    reviewed_by     INTEGER,
    description     TEXT NOT NULL,
    severity        VARCHAR(10) NOT NULL CHECK(severity IN ('Minor','Moderate','Severe')),
    date_reported   DATE NOT NULL,
    status          VARCHAR(20) DEFAULT 'Open' CHECK(status IN ('Open','Under Review','Resolved')),
    FOREIGN KEY (reservation_id) REFERENCES RESERVATION(reservation_id) ON DELETE CASCADE,
    FOREIGN KEY (member_id)      REFERENCES MEMBER(member_id) ON DELETE CASCADE,
    FOREIGN KEY (reviewed_by)    REFERENCES STAFF(employee_id)
);


-- 10. AUTHORIZATION

CREATE TABLE AUTHORIZATION (
    authorization_id    INTEGER PRIMARY KEY AUTOINCREMENT,
    member_id           INTEGER NOT NULL,
    authorization_type  VARCHAR(50) NOT NULL,
    completion_date     DATE NOT NULL,
    status              VARCHAR(20) DEFAULT 'Active' CHECK(status IN ('Active','Expired','Revoked')),
    FOREIGN KEY (member_id) REFERENCES MEMBER(member_id) ON DELETE CASCADE
);