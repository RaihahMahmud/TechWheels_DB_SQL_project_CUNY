-- ============================================================
-- TechWheels – SQL Queries for All Features
-- ============================================================

-- ─────────────────────────────────────────────────────────
-- SECTION A: DATA RETRIEVAL QUERIES (Feature Queries)
-- ─────────────────────────────────────────────────────────

-- Q1: All reservations by a specific member (by member_id)
SELECT r.reservation_id, m.first_name || ' ' || m.last_name AS member_name,
       v.make || ' ' || v.model AS vehicle,
       r.scheduled_pickup_time, r.scheduled_return_time, r.status, r.late_fee
FROM RESERVATION r
JOIN MEMBER m ON r.member_id = m.member_id
JOIN VEHICLE v ON r.vehicle_id = v.vehicle_id
WHERE r.member_id = ?;  -- pass member_id as parameter

-- Q2: All available vehicles at a specific hub
SELECT v.vehicle_id, v.make, v.model, v.year, v.vehicle_type,
       v.fuel_type, v.seating_cap, v.mileage
FROM VEHICLE v
WHERE v.hub_id = ?  -- pass hub_id
  AND v.status = 'Available';

-- Q3: All vehicles available of a specific type at a given hub
SELECT v.vehicle_id, v.make, v.model, v.color, v.license_plate
FROM VEHICLE v
WHERE v.hub_id = ?            -- hub_id
  AND v.vehicle_type = ?      -- vehicle_type
  AND v.status = 'Available';

-- Q4: Vehicles not maintained in the last 3 months
SELECT v.vehicle_id, v.make, v.model, v.license_plate,
       MAX(m.maintenance_date) AS last_maintenance
FROM VEHICLE v
LEFT JOIN MAINTENANCE m ON v.vehicle_id = m.vehicle_id
WHERE v.status != 'Retired'
GROUP BY v.vehicle_id
HAVING last_maintenance IS NULL
    OR last_maintenance < DATE('now', '-3 months');

-- Q5: All late returns with member info and late fees
SELECT r.reservation_id,
       m.first_name || ' ' || m.last_name AS member_name,
       v.make || ' ' || v.model AS vehicle,
       r.scheduled_return_time, r.actual_return_time,
       r.late_fee
FROM RESERVATION r
JOIN MEMBER m ON r.member_id = m.member_id
JOIN VEHICLE v ON r.vehicle_id = v.vehicle_id
WHERE r.actual_return_time > r.scheduled_return_time
ORDER BY r.late_fee DESC;

-- Q6: Maintenance records by a specific staff member
SELECT m.maintenance_id,
       v.make || ' ' || v.model AS vehicle,
       m.maintenance_date, m.description, m.cost
FROM MAINTENANCE m
JOIN VEHICLE v ON m.vehicle_id = v.vehicle_id
WHERE m.employee_id = ?;

-- Q7: Top 10 most-used vehicles by trip count
SELECT v.vehicle_id, v.make, v.model, v.vehicle_type,
       COUNT(r.reservation_id) AS total_trips
FROM VEHICLE v
LEFT JOIN RESERVATION r ON v.vehicle_id = r.vehicle_id
GROUP BY v.vehicle_id
ORDER BY total_trips DESC
LIMIT 10;

-- Q8: Reservations scheduled between two dates
SELECT r.reservation_id,
       m.first_name || ' ' || m.last_name AS member,
       v.make || ' ' || v.model AS vehicle,
       r.scheduled_pickup_time, r.status
FROM RESERVATION r
JOIN MEMBER m ON r.member_id = m.member_id
JOIN VEHICLE v ON r.vehicle_id = v.vehicle_id
WHERE r.scheduled_pickup_time BETWEEN ? AND ?
ORDER BY r.scheduled_pickup_time;

-- Q9: All incidents reported by a specific member
SELECT i.incident_id, i.description, i.severity, i.date_reported, i.status,
       s.first_name || ' ' || s.last_name AS reviewed_by
FROM INCIDENT i
LEFT JOIN STAFF s ON i.reviewed_by = s.employee_id
WHERE i.member_id = ?;

-- Q10: Members with 3+ late returns in a 6-month window (suspension candidates)
SELECT m.member_id, m.first_name || ' ' || m.last_name AS member_name,
       m.email, COUNT(*) AS late_count
FROM RESERVATION r
JOIN MEMBER m ON r.member_id = m.member_id
WHERE r.actual_return_time > r.scheduled_return_time
  AND r.actual_return_time >= DATE('now', '-6 months')
GROUP BY r.member_id
HAVING late_count >= 3;

-- ─────────────────────────────────────────────────────────
-- SECTION B: UPDATE QUERIES
-- ─────────────────────────────────────────────────────────

-- U1: Update member membership tier
UPDATE MEMBER SET membership_type = ? WHERE member_id = ?;

-- U2: Suspend a member
UPDATE MEMBER SET status = 'Suspended' WHERE member_id = ?;

-- U3: Update vehicle status (e.g., mark as under maintenance)
UPDATE VEHICLE SET status = ? WHERE vehicle_id = ?;

-- U4: Complete a reservation (set actual return info)
UPDATE RESERVATION
SET actual_return_time = ?,
    return_odometer = ?,
    return_hub_id = ?,
    late_fee = ?,
    status = ?
WHERE reservation_id = ?;

-- U5: Update vehicle mileage after a trip
UPDATE VEHICLE SET mileage = ? WHERE vehicle_id = ?;

-- U6: Update hub available spots
UPDATE HUB SET available_spots = ? WHERE hub_id = ?;

-- U7: Mark incident as resolved
UPDATE INCIDENT SET status = 'Resolved', reviewed_by = ? WHERE incident_id = ?;

-- ─────────────────────────────────────────────────────────
-- SECTION C: DELETE QUERIES
-- ─────────────────────────────────────────────────────────

-- D1: Cancel a reservation
DELETE FROM RESERVATION WHERE reservation_id = ? AND status = 'Pending';

-- D2: Retire a vehicle (soft delete via status)
UPDATE VEHICLE SET status = 'Retired' WHERE vehicle_id = ?;

-- D3: Remove authorization record
DELETE FROM AUTHORIZATION WHERE authorization_id = ?;

-- D4: Remove a staff-hub assignment
DELETE FROM STAFF_HUB WHERE employee_id = ? AND hub_id = ?;

-- ─────────────────────────────────────────────────────────
-- SECTION D: REPORT QUERIES
-- ─────────────────────────────────────────────────────────

-- R1: Fleet Utilization Report
SELECT
    v.vehicle_type,
    COUNT(*) AS total_vehicles,
    SUM(CASE WHEN v.status = 'Checked Out' THEN 1 ELSE 0 END) AS checked_out,
    SUM(CASE WHEN v.status = 'Available'   THEN 1 ELSE 0 END) AS available,
    SUM(CASE WHEN v.status = 'Maintenance' THEN 1 ELSE 0 END) AS in_maintenance,
    ROUND(100.0 * SUM(CASE WHEN v.status = 'Checked Out' THEN 1 ELSE 0 END) / COUNT(*), 1) AS utilization_pct
FROM VEHICLE v
WHERE v.status != 'Retired'
GROUP BY v.vehicle_type
ORDER BY utilization_pct DESC;

-- R2: Revenue by Membership Tier
SELECT
    m.membership_type,
    COUNT(DISTINCT m.member_id) AS total_members,
    COUNT(r.reservation_id) AS total_trips,
    SUM(r.late_fee) AS total_late_fees
FROM MEMBER m
LEFT JOIN RESERVATION r ON m.member_id = r.member_id
GROUP BY m.membership_type;

-- R3: Hub Popularity Report
SELECT
    h.name AS hub_name,
    COUNT(r.reservation_id) AS pickup_count,
    h.total_spots,
    h.available_spots
FROM HUB h
LEFT JOIN RESERVATION r ON h.hub_id = r.pickup_hub_id
GROUP BY h.hub_id
ORDER BY pickup_count DESC;

-- R4: Maintenance Cost per Vehicle (past year)
SELECT
    v.vehicle_id, v.make || ' ' || v.model AS vehicle,
    COUNT(m.maintenance_id) AS service_count,
    SUM(m.cost) AS total_cost
FROM VEHICLE v
LEFT JOIN MAINTENANCE m ON v.vehicle_id = m.vehicle_id
  AND m.maintenance_date >= DATE('now', '-1 year')
GROUP BY v.vehicle_id
ORDER BY total_cost DESC;

-- R5: Member Activity Report
SELECT
    m.member_id,
    m.first_name || ' ' || m.last_name AS member_name,
    m.membership_type,
    COUNT(r.reservation_id) AS total_trips,
    COALESCE(SUM(r.late_fee), 0) AS total_fines,
    m.status
FROM MEMBER m
LEFT JOIN RESERVATION r ON m.member_id = r.member_id
GROUP BY m.member_id
ORDER BY total_trips DESC;

-- R6: Overdue Returns (currently active but past return time)
SELECT
    r.reservation_id,
    m.first_name || ' ' || m.last_name AS member_name,
    m.email, m.phone,
    v.make || ' ' || v.model AS vehicle,
    v.license_plate,
    r.scheduled_return_time,
    ROUND((JULIANDAY('now') - JULIANDAY(r.scheduled_return_time)) * 24, 1) AS hours_overdue
FROM RESERVATION r
JOIN MEMBER m ON r.member_id = m.member_id
JOIN VEHICLE v ON r.vehicle_id = v.vehicle_id
WHERE r.status = 'Active'
  AND r.scheduled_return_time < DATETIME('now')
ORDER BY hours_overdue DESC;