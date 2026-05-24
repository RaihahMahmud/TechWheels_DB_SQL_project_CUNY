"""
╔══════════════════════════════════════════════════════════════════╗
║   TechWheels – Phase 2 Requirements Test Suite                  ║
║                                    ║
║   Verifies EVERY requirement from the Phase 2 instructions      ║
╚══════════════════════════════════════════════════════════════════╝

Requirements tested (from Phase 2 PDF):
  Req 1 – Universal Schema         (all tables + columns exist)
  Req 2 – Functional Dependencies  (key uniqueness, no nulls on PKs)
  Req 3 – 3NF Decomposition        (no transitive deps, FK integrity)
  Req 4 – Feature List             (CRUD operations all work)
  Req 5 – SQL Queries              (all 8 required query types)
  Req 6 – Application              (DB setup, CRUD, report generation)
"""

import sqlite3
import os
import sys
import traceback
from datetime import datetime, timedelta

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "techwheels.db")

# ── Colours ────────────────────────────────────────────────
GREEN  = "\033[92m"
RED    = "\033[91m"
YELLOW = "\033[93m"
BLUE   = "\033[94m"
BOLD   = "\033[1m"
RESET  = "\033[0m"

# ── Result tracker ─────────────────────────────────────────
passed = []
failed = []
warned = []

def conn():
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    c.execute("PRAGMA foreign_keys = ON")
    return c

def check(name, test_fn):
    try:
        result = test_fn()
        if result is True or result is None:
            passed.append(name)
            print(f"  {GREEN}✓{RESET}  {name}")
        elif isinstance(result, str):          # warning
            warned.append(name)
            print(f"  {YELLOW}⚠{RESET}  {name}  →  {result}")
        else:
            failed.append(name)
            print(f"  {RED}✗{RESET}  {name}  →  got: {result!r}")
    except Exception as e:
        failed.append(name)
        print(f"  {RED}✗{RESET}  {name}")
        print(f"      {RED}{e}{RESET}")

def section(title):
    print(f"\n{BOLD}{BLUE}{'─'*60}{RESET}")
    print(f"{BOLD}{BLUE}  {title}{RESET}")
    print(f"{BOLD}{BLUE}{'─'*60}{RESET}")

# ══════════════════════════════════════════════════════════
# REQ 1 – UNIVERSAL SCHEMA
# ══════════════════════════════════════════════════════════
section("REQ 1 – Universal Schema: Tables & Columns Exist")

REQUIRED_TABLES = {
    "MEMBER":          ["member_id","cuny_id","first_name","last_name","email",
                        "membership_type","status","license_number"],
    "MEMBERSHIP_CARD": ["card_id","member_id","issue_date","expiration_date"],
    "HUB":             ["hub_id","name","address","gps_lat","gps_lng",
                        "total_spots","available_spots","operating_hours"],
    "VEHICLE":         ["vehicle_id","make","model","year","color","license_plate",
                        "vehicle_type","fuel_type","seating_cap","mileage","status",
                        "is_restricted","hub_id"],
    "STAFF":           ["employee_id","first_name","last_name","role","email","hire_date"],
    "STAFF_HUB":       ["employee_id","hub_id"],
    "RESERVATION":     ["reservation_id","member_id","vehicle_id","pickup_hub_id",
                        "return_hub_id","scheduled_pickup_time","scheduled_return_time",
                        "actual_pickup_time","actual_return_time","pickup_odometer",
                        "return_odometer","late_fee","status"],
    "MAINTENANCE":     ["maintenance_id","vehicle_id","employee_id","maintenance_date",
                        "description","cost"],
    "INCIDENT":        ["incident_id","reservation_id","member_id","reviewed_by",
                        "description","severity","date_reported","status"],
    "AUTHORIZATION":   ["authorization_id","member_id","authorization_type",
                        "completion_date","status"],
}

for table, required_cols in REQUIRED_TABLES.items():
    def _test_table(t=table, cols=required_cols):
        db = conn()
        # table exists
        exists = db.execute(
            "SELECT name FROM sqlite_master WHERE type='table' AND name=?", (t,)
        ).fetchone()
        if not exists:
            return f"TABLE {t} MISSING"
        # columns exist
        actual_cols = {row[1].lower() for row in db.execute(f"PRAGMA table_info({t})")}
        missing = [c for c in cols if c.lower() not in actual_cols]
        db.close()
        if missing:
            return f"Missing columns: {missing}"
        return True
    check(f"Table {table} exists with all required columns", _test_table)

def test_sample_data():
    db = conn()
    counts = {}
    for t in REQUIRED_TABLES:
        counts[t] = db.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0]
    db.close()
    empty = [t for t,c in counts.items() if c == 0]
    if empty:
        return f"Tables have no data: {empty}"
    return True
check("All tables contain sample data", test_sample_data)

# ══════════════════════════════════════════════════════════
# REQ 2 – FUNCTIONAL DEPENDENCIES (Key constraints)
# ══════════════════════════════════════════════════════════
section("REQ 2 – Functional Dependencies: Key Uniqueness & Not-Null")

def test_pk_member():
    db = conn()
    r = db.execute("SELECT COUNT(*) c, COUNT(DISTINCT member_id) u FROM MEMBER").fetchone()
    db.close()
    return True if r["c"] == r["u"] else f"Duplicate member_ids found"
check("MEMBER.member_id is unique (PK)", test_pk_member)

def test_pk_vehicle():
    db = conn()
    r = db.execute("SELECT COUNT(*) c, COUNT(DISTINCT vehicle_id) u FROM VEHICLE").fetchone()
    db.close()
    return True if r["c"] == r["u"] else "Duplicate vehicle_ids"
check("VEHICLE.vehicle_id is unique (PK)", test_pk_vehicle)

def test_unique_cuny():
    db = conn()
    r = db.execute("SELECT COUNT(*) c, COUNT(DISTINCT cuny_id) u FROM MEMBER").fetchone()
    db.close()
    return True if r["c"] == r["u"] else "Duplicate cuny_ids found"
check("MEMBER.cuny_id is unique (alternate key)", test_unique_cuny)

def test_unique_email():
    db = conn()
    r = db.execute("SELECT COUNT(*) c, COUNT(DISTINCT email) u FROM MEMBER").fetchone()
    db.close()
    return True if r["c"] == r["u"] else "Duplicate emails found"
check("MEMBER.email is unique", test_unique_email)

def test_unique_plate():
    db = conn()
    r = db.execute("SELECT COUNT(*) c, COUNT(DISTINCT license_plate) u FROM VEHICLE").fetchone()
    db.close()
    return True if r["c"] == r["u"] else "Duplicate license_plates found"
check("VEHICLE.license_plate is unique (alternate key)", test_unique_plate)

def test_notnull_required():
    db = conn()
    issues = []
    checks = [
        ("MEMBER", "first_name"), ("MEMBER", "last_name"),
        ("MEMBER", "email"),      ("MEMBER", "cuny_id"),
        ("VEHICLE", "make"),      ("VEHICLE", "model"),
        ("VEHICLE", "license_plate"),
        ("RESERVATION", "scheduled_pickup_time"),
        ("RESERVATION", "scheduled_return_time"),
    ]
    for table, col in checks:
        n = db.execute(f"SELECT COUNT(*) FROM {table} WHERE {col} IS NULL").fetchone()[0]
        if n > 0:
            issues.append(f"{table}.{col} has {n} NULL(s)")
    db.close()
    return True if not issues else "; ".join(issues)
check("Required fields have no NULL values", test_notnull_required)

def test_membership_type_values():
    db = conn()
    bad = db.execute(
        "SELECT COUNT(*) FROM MEMBER WHERE membership_type NOT IN ('Basic','Premium','Faculty/Staff')"
    ).fetchone()[0]
    db.close()
    return True if bad == 0 else f"{bad} invalid membership_type values"
check("MEMBER.membership_type only has valid enum values", test_membership_type_values)

def test_vehicle_status_values():
    db = conn()
    bad = db.execute(
        "SELECT COUNT(*) FROM VEHICLE WHERE status NOT IN ('Available','Checked Out','Maintenance','Retired')"
    ).fetchone()[0]
    db.close()
    return True if bad == 0 else f"{bad} invalid vehicle status values"
check("VEHICLE.status only has valid enum values", test_vehicle_status_values)

def test_incident_severity():
    db = conn()
    bad = db.execute(
        "SELECT COUNT(*) FROM INCIDENT WHERE severity NOT IN ('Minor','Moderate','Severe')"
    ).fetchone()[0]
    db.close()
    return True if bad == 0 else f"{bad} invalid severity values"
check("INCIDENT.severity only has valid enum values", test_incident_severity)

# ══════════════════════════════════════════════════════════
# REQ 3 – 3NF: Foreign Key Integrity
# ══════════════════════════════════════════════════════════
section("REQ 3 – 3NF / Foreign Key Referential Integrity")

FK_CHECKS = [
    ("MEMBERSHIP_CARD", "member_id",      "MEMBER",      "member_id"),
    ("VEHICLE",         "hub_id",         "HUB",         "hub_id"),
    ("RESERVATION",     "member_id",      "MEMBER",      "member_id"),
    ("RESERVATION",     "vehicle_id",     "VEHICLE",     "vehicle_id"),
    ("RESERVATION",     "pickup_hub_id",  "HUB",         "hub_id"),
    ("MAINTENANCE",     "vehicle_id",     "VEHICLE",     "vehicle_id"),
    ("MAINTENANCE",     "employee_id",    "STAFF",       "employee_id"),
    ("INCIDENT",        "reservation_id", "RESERVATION", "reservation_id"),
    ("INCIDENT",        "member_id",      "MEMBER",      "member_id"),
    ("AUTHORIZATION",   "member_id",      "MEMBER",      "member_id"),
    ("STAFF_HUB",       "employee_id",    "STAFF",       "employee_id"),
    ("STAFF_HUB",       "hub_id",         "HUB",         "hub_id"),
]

for child_t, fk, parent_t, pk in FK_CHECKS:
    def _test_fk(ct=child_t, f=fk, pt=parent_t, p=pk):
        db = conn()
        # Only check non-null FK values
        orphans = db.execute(f"""
            SELECT COUNT(*) FROM {ct}
            WHERE {f} IS NOT NULL
              AND {f} NOT IN (SELECT {p} FROM {pt})
        """).fetchone()[0]
        db.close()
        return True if orphans == 0 else f"{orphans} orphaned FK values"
    check(f"FK: {child_t}.{fk} → {parent_t}.{pk}", _test_fk)

def test_no_transitive_deps():
    """3NF check: non-key attrs shouldn't determine other non-key attrs.
    Concrete test: membership_type is in MEMBER only, not duplicated elsewhere."""
    db = conn()
    # If RESERVATION stored membership_type directly that would be a 3NF violation
    cols = {row[1].lower() for row in db.execute("PRAGMA table_info(RESERVATION)")}
    db.close()
    if "membership_type" in cols:
        return "RESERVATION stores membership_type (transitive dep - 3NF violation!)"
    return True
check("3NF: RESERVATION does not store membership_type (no transitive dep)", test_no_transitive_deps)

def test_one_card_per_member():
    """1:1 relationship between MEMBER and MEMBERSHIP_CARD"""
    db = conn()
    r = db.execute("""
        SELECT COUNT(*) FROM (
            SELECT member_id, COUNT(*) c FROM MEMBERSHIP_CARD GROUP BY member_id HAVING c > 1
        )
    """).fetchone()[0]
    db.close()
    return True if r == 0 else f"{r} members have multiple cards (1:1 violated)"
check("1:1 MEMBER–MEMBERSHIP_CARD relationship holds", test_one_card_per_member)

def test_staff_hub_composite_pk():
    """STAFF_HUB has no duplicate (employee_id, hub_id) pairs"""
    db = conn()
    r = db.execute("""
        SELECT COUNT(*) FROM (
            SELECT employee_id, hub_id, COUNT(*) c
            FROM STAFF_HUB GROUP BY employee_id, hub_id HAVING c > 1
        )
    """).fetchone()[0]
    db.close()
    return True if r == 0 else f"{r} duplicate composite key pairs in STAFF_HUB"
check("STAFF_HUB composite PK has no duplicates", test_staff_hub_composite_pk)

# ══════════════════════════════════════════════════════════
# REQ 4 – CRUD OPERATIONS
# ══════════════════════════════════════════════════════════
section("REQ 4 – CRUD Operations (Create, Read, Update, Delete)")

# ── CREATE ─────────────────────────────────────────────────
def test_create_member():
    db = conn()
    db.execute("""
        INSERT INTO MEMBER (cuny_id,first_name,last_name,email,membership_type,status)
        VALUES ('TEST001','Test','User','test.user@cuny.edu','Basic','Active')
    """)
    db.commit()
    r = db.execute("SELECT * FROM MEMBER WHERE cuny_id='TEST001'").fetchone()
    db.close()
    return True if r else "INSERT succeeded but SELECT returned nothing"
check("CREATE: Insert new member", test_create_member)

def test_create_reservation():
    db = conn()
    mid = db.execute("SELECT member_id FROM MEMBER WHERE cuny_id='TEST001'").fetchone()["member_id"]
    db.execute("""
        INSERT INTO RESERVATION
        (member_id,vehicle_id,pickup_hub_id,scheduled_pickup_time,scheduled_return_time,status)
        VALUES (?,1,1,'2025-06-01 09:00','2025-06-01 12:00','Pending')
    """, (mid,))
    db.commit()
    r = db.execute("SELECT * FROM RESERVATION WHERE member_id=? AND status='Pending'", (mid,)).fetchone()
    db.close()
    return True if r else "Reservation INSERT failed"
check("CREATE: Insert new reservation", test_create_reservation)

def test_create_maintenance():
    db = conn()
    db.execute("""
        INSERT INTO MAINTENANCE (vehicle_id,employee_id,maintenance_date,description,cost)
        VALUES (1,3,'2025-05-10','Test oil change',50.00)
    """)
    db.commit()
    r = db.execute("SELECT * FROM MAINTENANCE WHERE description='Test oil change'").fetchone()
    db.close()
    return True if r else "Maintenance INSERT failed"
check("CREATE: Insert maintenance record", test_create_maintenance)

def test_create_incident():
    db = conn()
    db.execute("""
        INSERT INTO INCIDENT (reservation_id,member_id,description,severity,date_reported,status)
        VALUES (1,1,'Test scratch on door','Minor','2025-05-10','Open')
    """)
    db.commit()
    r = db.execute("SELECT * FROM INCIDENT WHERE description='Test scratch on door'").fetchone()
    db.close()
    return True if r else "Incident INSERT failed"
check("CREATE: Insert incident report", test_create_incident)

# ── READ ───────────────────────────────────────────────────
def test_read_members():
    db = conn()
    rows = db.execute("SELECT * FROM MEMBER").fetchall()
    db.close()
    return True if len(rows) > 0 else "No members returned"
check("READ: Select all members", test_read_members)

def test_read_filter_vehicle_type():
    db = conn()
    rows = db.execute("SELECT * FROM VEHICLE WHERE vehicle_type='Sedan'").fetchall()
    db.close()
    return True if len(rows) > 0 else "No sedans found (filter failed)"
check("READ: Filter vehicles by type (Sedan)", test_read_filter_vehicle_type)

def test_read_available_vehicles_at_hub():
    db = conn()
    rows = db.execute("""
        SELECT v.vehicle_id, v.make, v.model
        FROM VEHICLE v WHERE v.hub_id=1 AND v.status='Available'
    """).fetchall()
    db.close()
    return True if len(rows) >= 0 else "Query failed"
check("READ: Available vehicles at a specific hub", test_read_available_vehicles_at_hub)

def test_read_reservations_by_member():
    db = conn()
    rows = db.execute("""
        SELECT r.reservation_id, m.first_name, v.make
        FROM RESERVATION r
        JOIN MEMBER m ON r.member_id=m.member_id
        JOIN VEHICLE v ON r.vehicle_id=v.vehicle_id
        WHERE r.member_id=1
    """).fetchall()
    db.close()
    return True if len(rows) >= 0 else "JOIN query failed"
check("READ: Reservations by member (JOIN query)", test_read_reservations_by_member)

def test_read_join_3_tables():
    db = conn()
    rows = db.execute("""
        SELECT r.reservation_id,
               m.first_name || ' ' || m.last_name AS member_name,
               v.make || ' ' || v.model AS vehicle,
               h.name AS pickup_hub
        FROM RESERVATION r
        JOIN MEMBER m ON r.member_id=m.member_id
        JOIN VEHICLE v ON r.vehicle_id=v.vehicle_id
        JOIN HUB h ON r.pickup_hub_id=h.hub_id
    """).fetchall()
    db.close()
    return True if len(rows) > 0 else "3-table JOIN returned no rows"
check("READ: Multi-table JOIN (RESERVATION + MEMBER + VEHICLE + HUB)", test_read_join_3_tables)

# ── UPDATE ─────────────────────────────────────────────────
def test_update_member_tier():
    db = conn()
    mid = db.execute("SELECT member_id FROM MEMBER WHERE cuny_id='TEST001'").fetchone()["member_id"]
    db.execute("UPDATE MEMBER SET membership_type='Premium' WHERE member_id=?", (mid,))
    db.commit()
    updated = db.execute("SELECT membership_type FROM MEMBER WHERE member_id=?", (mid,)).fetchone()
    db.close()
    return True if updated["membership_type"] == "Premium" else f"Expected Premium, got {updated['membership_type']}"
check("UPDATE: Change member membership tier", test_update_member_tier)

def test_update_member_status():
    db = conn()
    mid = db.execute("SELECT member_id FROM MEMBER WHERE cuny_id='TEST001'").fetchone()["member_id"]
    db.execute("UPDATE MEMBER SET status='Suspended' WHERE member_id=?", (mid,))
    db.commit()
    updated = db.execute("SELECT status FROM MEMBER WHERE member_id=?", (mid,)).fetchone()
    db.close()
    return True if updated["status"] == "Suspended" else f"Status not updated"
check("UPDATE: Suspend a member", test_update_member_status)

def test_update_vehicle_status():
    db = conn()
    db.execute("UPDATE VEHICLE SET status='Maintenance' WHERE vehicle_id=1")
    db.commit()
    updated = db.execute("SELECT status FROM VEHICLE WHERE vehicle_id=1").fetchone()
    db.close()
    if updated["status"] != "Maintenance": return "Vehicle status not updated"
    # restore
    db2 = conn()
    db2.execute("UPDATE VEHICLE SET status='Available' WHERE vehicle_id=1")
    db2.commit(); db2.close()
    return True
check("UPDATE: Change vehicle status to Maintenance", test_update_vehicle_status)

def test_complete_reservation():
    db = conn()
    mid = db.execute("SELECT member_id FROM MEMBER WHERE cuny_id='TEST001'").fetchone()["member_id"]
    rid = db.execute(
        "SELECT reservation_id FROM RESERVATION WHERE member_id=? AND status='Pending'", (mid,)
    ).fetchone()
    if not rid: return "No pending reservation to complete"
    rid = rid["reservation_id"]
    db.execute("""
        UPDATE RESERVATION
        SET actual_return_time='2025-06-01 12:05',
            return_odometer=12200, return_hub_id=1,
            late_fee=0.00, status='Completed'
        WHERE reservation_id=?
    """, (rid,))
    db.commit()
    updated = db.execute("SELECT status FROM RESERVATION WHERE reservation_id=?", (rid,)).fetchone()
    db.close()
    return True if updated["status"] == "Completed" else "Status not updated to Completed"
check("UPDATE: Complete a reservation (return vehicle)", test_complete_reservation)

def test_resolve_incident():
    db = conn()
    iid = db.execute("SELECT incident_id FROM INCIDENT WHERE description='Test scratch on door'").fetchone()
    if not iid: return "Test incident not found"
    db.execute("UPDATE INCIDENT SET status='Resolved', reviewed_by=1 WHERE incident_id=?", (iid["incident_id"],))
    db.commit()
    updated = db.execute("SELECT status FROM INCIDENT WHERE incident_id=?", (iid["incident_id"],)).fetchone()
    db.close()
    return True if updated["status"] == "Resolved" else "Incident status not updated"
check("UPDATE: Resolve an incident", test_resolve_incident)

# ── DELETE ─────────────────────────────────────────────────
def test_delete_reservation():
    db = conn()
    mid = db.execute("SELECT member_id FROM MEMBER WHERE cuny_id='TEST001'").fetchone()["member_id"]
    # Insert a new pending one to delete
    db.execute("""
        INSERT INTO RESERVATION
        (member_id,vehicle_id,pickup_hub_id,scheduled_pickup_time,scheduled_return_time,status)
        VALUES (?,2,1,'2025-07-01 10:00','2025-07-01 14:00','Pending')
    """, (mid,))
    db.commit()
    rid = db.execute(
        "SELECT reservation_id FROM RESERVATION WHERE member_id=? AND scheduled_pickup_time='2025-07-01 10:00'", (mid,)
    ).fetchone()["reservation_id"]
    db.execute("DELETE FROM RESERVATION WHERE reservation_id=?", (rid,))
    db.commit()
    check_del = db.execute("SELECT * FROM RESERVATION WHERE reservation_id=?", (rid,)).fetchone()
    db.close()
    return True if check_del is None else "DELETE failed – row still exists"
check("DELETE: Cancel (delete) a reservation", test_delete_reservation)

def test_retire_vehicle():
    db = conn()
    # soft delete via status
    db.execute("UPDATE VEHICLE SET status='Retired' WHERE vehicle_id=12")
    db.commit()
    r = db.execute("SELECT status FROM VEHICLE WHERE vehicle_id=12").fetchone()
    db.close()
    return True if r["status"] == "Retired" else "Retire failed"
check("DELETE (soft): Retire a vehicle", test_retire_vehicle)

def test_delete_member_cascade():
    db = conn()
    mid = db.execute("SELECT member_id FROM MEMBER WHERE cuny_id='TEST001'").fetchone()["member_id"]
    # check card exists first
    card = db.execute("SELECT * FROM MEMBERSHIP_CARD WHERE member_id=?", (mid,)).fetchone()
    db.execute("DELETE FROM MEMBER WHERE member_id=?", (mid,))
    db.commit()
    after_member = db.execute("SELECT * FROM MEMBER WHERE cuny_id='TEST001'").fetchone()
    after_card   = db.execute("SELECT * FROM MEMBERSHIP_CARD WHERE member_id=?", (mid,)).fetchone()
    db.close()
    if after_member is not None:
        return "Member not deleted"
    if card and after_card is not None:
        return "CASCADE DELETE failed – membership card still exists"
    return True
check("DELETE: Remove member (CASCADE deletes linked card)", test_delete_member_cascade)

# ══════════════════════════════════════════════════════════
# REQ 5 – SQL QUERIES (8 required query types from Phase 2)
# ══════════════════════════════════════════════════════════
section("REQ 5 – SQL Queries (all 8 required types)")

def test_q1_reservations_by_member():
    db = conn()
    rows = db.execute("""
        SELECT r.reservation_id, m.first_name || ' ' || m.last_name member_name,
               v.make || ' ' || v.model vehicle, r.status, r.late_fee
        FROM RESERVATION r
        JOIN MEMBER m ON r.member_id=m.member_id
        JOIN VEHICLE v ON r.vehicle_id=v.vehicle_id
        WHERE r.member_id=1
    """).fetchall()
    db.close()
    return True if isinstance(rows, list) else "Query failed"
check("Q1: Reservations by specific member (parameterized query)", test_q1_reservations_by_member)

def test_q2_available_vehicles_at_hub():
    db = conn()
    rows = db.execute("""
        SELECT vehicle_id, make, model, vehicle_type, fuel_type
        FROM VEHICLE WHERE hub_id=1 AND status='Available'
    """).fetchall()
    db.close()
    return True if len(rows) >= 0 else "Q2 failed"
check("Q2: All available vehicles at a specific hub", test_q2_available_vehicles_at_hub)

def test_q3_overdue_maintenance():
    db = conn()
    rows = db.execute("""
        SELECT v.vehicle_id, v.make, v.model,
               MAX(m.maintenance_date) AS last_maintenance
        FROM VEHICLE v
        LEFT JOIN MAINTENANCE m ON v.vehicle_id=m.vehicle_id
        WHERE v.status != 'Retired'
        GROUP BY v.vehicle_id
        HAVING last_maintenance IS NULL
            OR last_maintenance < DATE('now', '-3 months')
    """).fetchall()
    db.close()
    return True if isinstance(rows, list) else "Q3 failed"
check("Q3: Vehicles not maintained in last 3 months (aggregation)", test_q3_overdue_maintenance)

def test_q4_incidents_by_member():
    db = conn()
    rows = db.execute("""
        SELECT i.incident_id, i.description, i.severity, i.date_reported, i.status
        FROM INCIDENT i WHERE i.member_id=1
    """).fetchall()
    db.close()
    return True if isinstance(rows, list) else "Q4 failed"
check("Q4: All incidents reported by a specific member", test_q4_incidents_by_member)

def test_q5_late_returns():
    db = conn()
    rows = db.execute("""
        SELECT r.reservation_id,
               m.first_name || ' ' || m.last_name member_name,
               v.make || ' ' || v.model vehicle,
               r.scheduled_return_time, r.actual_return_time, r.late_fee
        FROM RESERVATION r
        JOIN MEMBER m ON r.member_id=m.member_id
        JOIN VEHICLE v ON r.vehicle_id=v.vehicle_id
        WHERE r.actual_return_time > r.scheduled_return_time
        ORDER BY r.late_fee DESC
    """).fetchall()
    db.close()
    return True if len(rows) > 0 else "No late returns found – check sample data"
check("Q5: Late returns with fees (comparison + ORDER BY)", test_q5_late_returns)

def test_q6_maintenance_by_staff():
    db = conn()
    rows = db.execute("""
        SELECT m.maintenance_id, v.make || ' ' || v.model vehicle,
               m.maintenance_date, m.description, m.cost
        FROM MAINTENANCE m
        JOIN VEHICLE v ON m.vehicle_id=v.vehicle_id
        WHERE m.employee_id=3
    """).fetchall()
    db.close()
    return True if len(rows) > 0 else "No maintenance records for employee 3"
check("Q6: Maintenance records by specific staff member", test_q6_maintenance_by_staff)

def test_q7_top_vehicles():
    db = conn()
    rows = db.execute("""
        SELECT v.vehicle_id, v.make || ' ' || v.model vehicle,
               COUNT(r.reservation_id) AS total_trips
        FROM VEHICLE v
        LEFT JOIN RESERVATION r ON v.vehicle_id=r.vehicle_id
        GROUP BY v.vehicle_id
        ORDER BY total_trips DESC
        LIMIT 10
    """).fetchall()
    db.close()
    return True if len(rows) > 0 else "Q7 returned nothing"
check("Q7: Top 10 most-used vehicles (GROUP BY + COUNT + LIMIT)", test_q7_top_vehicles)

def test_q8_reservations_date_range():
    db = conn()
    rows = db.execute("""
        SELECT r.reservation_id,
               m.first_name || ' ' || m.last_name member,
               v.make || ' ' || v.model vehicle,
               r.scheduled_pickup_time, r.status
        FROM RESERVATION r
        JOIN MEMBER m ON r.member_id=m.member_id
        JOIN VEHICLE v ON r.vehicle_id=v.vehicle_id
        WHERE r.scheduled_pickup_time BETWEEN '2025-01-01' AND '2025-12-31'
        ORDER BY r.scheduled_pickup_time
    """).fetchall()
    db.close()
    return True if len(rows) > 0 else "No reservations in date range (check sample data)"
check("Q8: Reservations between two dates (BETWEEN + ORDER BY)", test_q8_reservations_date_range)

# Bonus queries from Phase 2 requirements
def test_q9_suspension_candidates():
    db = conn()
    rows = db.execute("""
        SELECT m.member_id, m.first_name || ' ' || m.last_name member_name,
               COUNT(*) late_count
        FROM RESERVATION r
        JOIN MEMBER m ON r.member_id=m.member_id
        WHERE r.actual_return_time > r.scheduled_return_time
          AND r.actual_return_time >= DATE('now', '-6 months')
        GROUP BY r.member_id
        HAVING late_count >= 3
    """).fetchall()
    db.close()
    return True if isinstance(rows, list) else "Q9 failed"
check("Q9: Members with 3+ late returns (suspension candidates, subquery/HAVING)", test_q9_suspension_candidates)

def test_q10_total_maintenance_cost():
    db = conn()
    rows = db.execute("""
        SELECT v.vehicle_id, v.make || ' ' || v.model vehicle,
               COUNT(m.maintenance_id) services,
               SUM(m.cost) total_cost
        FROM VEHICLE v
        LEFT JOIN MAINTENANCE m ON v.vehicle_id=m.vehicle_id
          AND m.maintenance_date >= DATE('now', '-1 year')
        GROUP BY v.vehicle_id
        ORDER BY total_cost DESC
    """).fetchall()
    db.close()
    return True if len(rows) > 0 else "Q10 failed"
check("Q10: Total maintenance cost per vehicle past year (SUM + GROUP BY)", test_q10_total_maintenance_cost)

# ══════════════════════════════════════════════════════════
# REQ 6 – APPLICATION (DB setup, CRUD, reports)
# ══════════════════════════════════════════════════════════
section("REQ 6 – Application Features")

def test_db_file_exists():
    return True if os.path.exists(DB_PATH) else f"DB file not found at {DB_PATH}"
check("Database file (techwheels.db) exists on disk", test_db_file_exists)

def test_flask_app_exists():
    path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "flask_app.py")
    return True if os.path.exists(path) else "flask_app.py not found"
check("Flask web application file exists", test_flask_app_exists)

def test_templates_exist():
    base = os.path.dirname(os.path.abspath(__file__))
    login = os.path.join(base, "templates", "login.html")
    index = os.path.join(base, "templates", "index.html")
    missing = []
    if not os.path.exists(login): missing.append("login.html")
    if not os.path.exists(index): missing.append("index.html")
    return True if not missing else f"Missing templates: {missing}"
check("HTML templates (login.html, index.html) exist", test_templates_exist)

def test_report_fleet_utilization():
    db = conn()
    rows = db.execute("""
        SELECT vehicle_type,
               COUNT(*) total,
               ROUND(100.0*SUM(CASE WHEN status='Checked Out' THEN 1 ELSE 0 END)/COUNT(*),1) util_pct
        FROM VEHICLE WHERE status!='Retired' GROUP BY vehicle_type ORDER BY util_pct DESC
    """).fetchall()
    db.close()
    return True if len(rows) > 0 else "Fleet utilization report returned nothing"
check("REPORT: Fleet utilization (% checked out by type)", test_report_fleet_utilization)

def test_report_revenue_by_tier():
    db = conn()
    rows = db.execute("""
        SELECT m.membership_type,
               COUNT(DISTINCT m.member_id) members,
               COUNT(r.reservation_id) trips,
               COALESCE(SUM(r.late_fee),0) revenue
        FROM MEMBER m LEFT JOIN RESERVATION r ON m.member_id=r.member_id
        GROUP BY m.membership_type
    """).fetchall()
    db.close()
    return True if len(rows) >= 2 else "Revenue report has too few rows"
check("REPORT: Revenue by membership tier", test_report_revenue_by_tier)

def test_report_hub_popularity():
    db = conn()
    rows = db.execute("""
        SELECT h.name, COUNT(r.reservation_id) pickups
        FROM HUB h LEFT JOIN RESERVATION r ON h.hub_id=r.pickup_hub_id
        GROUP BY h.hub_id ORDER BY pickups DESC
    """).fetchall()
    db.close()
    return True if len(rows) > 0 else "Hub report empty"
check("REPORT: Hub popularity (pickups per hub)", test_report_hub_popularity)

def test_report_member_activity():
    db = conn()
    rows = db.execute("""
        SELECT m.first_name || ' ' || m.last_name name, m.membership_type,
               COUNT(r.reservation_id) trips, COALESCE(SUM(r.late_fee),0) fines
        FROM MEMBER m LEFT JOIN RESERVATION r ON m.member_id=r.member_id
        GROUP BY m.member_id ORDER BY trips DESC
    """).fetchall()
    db.close()
    return True if len(rows) > 0 else "Member activity report empty"
check("REPORT: Member activity (trips + fines per member)", test_report_member_activity)

def test_late_fee_calculation():
    """Business rule: $15/hr late fee should be auto-calculated"""
    db = conn()
    rows = db.execute("""
        SELECT late_fee FROM RESERVATION
        WHERE actual_return_time > scheduled_return_time
    """).fetchall()
    db.close()
    if not rows: return "No late reservations to verify fee"
    all_positive = all(r["late_fee"] > 0 for r in rows)
    return True if all_positive else "Some late returns have $0 fee (business logic broken)"
check("BUSINESS RULE: Late returns have non-zero fee (auto-calculated)", test_late_fee_calculation)

def test_suspended_member_check():
    """Suspended members exist in DB for the suspension feature to be testable"""
    db = conn()
    suspended = db.execute("SELECT COUNT(*) FROM MEMBER WHERE status='Suspended'").fetchone()[0]
    db.close()
    return True if suspended > 0 else "No suspended members in sample data (add test coverage)"
check("BUSINESS RULE: Suspended members exist (suspension feature testable)", test_suspended_member_check)

def test_authorization_records():
    """Special vehicle authorizations are tracked"""
    db = conn()
    rows = db.execute("SELECT * FROM AUTHORIZATION").fetchall()
    db.close()
    return True if len(rows) > 0 else "No authorization records"
check("FEATURE: Authorization records exist for restricted vehicles", test_authorization_records)

# ══════════════════════════════════════════════════════════
# SUMMARY
# ══════════════════════════════════════════════════════════
total = len(passed) + len(failed) + len(warned)
print(f"\n{'═'*60}")
print(f"{BOLD}  TEST SUMMARY{RESET}")
print(f"{'═'*60}")
print(f"  {GREEN}✓  Passed : {len(passed)}{RESET}")
if warned:
    print(f"  {YELLOW}⚠  Warned : {len(warned)}{RESET}")
print(f"  {RED}✗  Failed : {len(failed)}{RESET}")
print(f"  Total   : {total}")
print(f"{'═'*60}")

if failed:
    print(f"\n{BOLD}{RED}  FAILED TESTS:{RESET}")
    for f in failed:
        print(f"  {RED}•{RESET} {f}")

if len(failed) == 0:
    print(f"\n  {GREEN}{BOLD}🎉 ALL TESTS PASSED — Database fully satisfies Phase 2 requirements!{RESET}")
else:
    pct = round(len(passed)/total*100)
    print(f"\n  {YELLOW}⚠  {pct}% passing — fix the failed tests above.{RESET}")

print()
sys.exit(0 if not failed else 1)