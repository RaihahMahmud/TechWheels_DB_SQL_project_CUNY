"""
╔══════════════════════════════════════════════════════════════════╗
║       TechWheels Campus Vehicle-Sharing Service                 ║
║       Database Application –                    ║
║       Student: Tahsin Noor |  ID:******                      ║
╚══════════════════════════════════════════════════════════════════╝
"""

import sqlite3
import os
import sys
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "techwheels.db")

# ──────────────────────────────────────────────
# DB HELPERS
# ──────────────────────────────────────────────
def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def run_query(sql, params=()):
    conn = get_conn()
    cur = conn.execute(sql, params)
    rows = cur.fetchall()
    conn.close()
    return rows

def run_write(sql, params=()):
    conn = get_conn()
    cur = conn.execute(sql, params)
    conn.commit()
    last_id = cur.lastrowid
    conn.close()
    return last_id

# ──────────────────────────────────────────────
# DISPLAY HELPERS
# ──────────────────────────────────────────────
def clear():
    os.system('cls' if os.name == 'nt' else 'clear')

def print_header(title):
    print("\n" + "═" * 60)
    print(f"  {title}")
    print("═" * 60)

def print_table(rows, headers=None):
    if not rows:
        print("  (no records found)")
        return
    if headers is None:
        headers = list(rows[0].keys())
    # Compute column widths
    widths = [len(h) for h in headers]
    data = [list(r) for r in rows]
    for row in data:
        for i, val in enumerate(row):
            widths[i] = max(widths[i], len(str(val) if val is not None else "NULL"))
    # Print
    sep = "+-" + "-+-".join("-" * w for w in widths) + "-+"
    fmt = "| " + " | ".join(f"{{:<{w}}}" for w in widths) + " |"
    print(sep)
    print(fmt.format(*headers))
    print(sep)
    for row in data:
        print(fmt.format(*[str(v) if v is not None else "NULL" for v in row]))
    print(sep)
    print(f"  {len(rows)} row(s)\n")

def input_required(prompt):
    while True:
        val = input(prompt).strip()
        if val:
            return val
        print("  ⚠ This field is required.")

def press_enter():
    input("\n  [Press ENTER to continue...]")

# ══════════════════════════════════════════════
# ───── MEMBER CRUD ─────────────────────────
# ══════════════════════════════════════════════

def member_menu():
    while True:
        print_header("👤 MEMBER MANAGEMENT")
        print("  1. View All Members")
        print("  2. Search Member by ID")
        print("  3. Register New Member")
        print("  4. Update Member Tier / Status")
        print("  5. Delete Member")
        print("  0. Back")
        choice = input("\n  Choice: ").strip()
        if choice == "1": view_members()
        elif choice == "2": search_member()
        elif choice == "3": add_member()
        elif choice == "4": update_member()
        elif choice == "5": delete_member()
        elif choice == "0": break

def view_members():
    print_header("All Members")
    rows = run_query("""
        SELECT member_id, cuny_id,
               first_name || ' ' || last_name AS name,
               email, membership_type, status
        FROM MEMBER ORDER BY member_id
    """)
    print_table(rows)
    press_enter()

def search_member():
    print_header("Search Member")
    mid = input_required("  Enter Member ID: ")
    rows = run_query("""
        SELECT member_id, cuny_id, first_name, middle_name, last_name,
               email, phone, address, license_number, license_expiry,
               membership_type, status
        FROM MEMBER WHERE member_id = ?
    """, (mid,))
    print_table(rows)
    press_enter()

def add_member():
    print_header("Register New Member")
    cuny_id   = input_required("  CUNY ID: ")
    first     = input_required("  First Name: ")
    middle    = input("  Middle Name (optional): ").strip() or None
    last      = input_required("  Last Name: ")
    email     = input_required("  Email: ")
    phone     = input("  Phone: ").strip() or None
    address   = input("  Address: ").strip() or None
    lic_num   = input("  License Number: ").strip() or None
    lic_exp   = input("  License Expiry (YYYY-MM-DD): ").strip() or None
    print("  Membership types: Basic | Premium | Faculty/Staff")
    mtype     = input_required("  Membership Type: ")

    mid = run_write("""
        INSERT INTO MEMBER
        (cuny_id, first_name, middle_name, last_name, email, phone, address,
         license_number, license_expiry, membership_type, status)
        VALUES (?,?,?,?,?,?,?,?,?,?,'Active')
    """, (cuny_id, first, middle, last, email, phone, address, lic_num, lic_exp, mtype))

    today = datetime.now().strftime("%Y-%m-%d")
    import datetime as dt
    exp   = (dt.date.today().replace(year=dt.date.today().year + 2)).strftime("%Y-%m-%d")
    run_write("INSERT INTO MEMBERSHIP_CARD (member_id, issue_date, expiration_date) VALUES (?,?,?)",
              (mid, today, exp))
    print(f"\n  ✅ Member registered successfully! Member ID = {mid}")
    press_enter()

def update_member():
    print_header("Update Member")
    mid = input_required("  Member ID to update: ")
    rows = run_query("SELECT * FROM MEMBER WHERE member_id = ?", (mid,))
    if not rows:
        print("  ❌ Member not found.")
        press_enter(); return
    print(f"  Current membership_type: {rows[0]['membership_type']}")
    print(f"  Current status:          {rows[0]['status']}")
    print("  Membership types: Basic | Premium | Faculty/Staff | (leave blank to keep)")
    new_type = input("  New Membership Type: ").strip() or rows[0]['membership_type']
    print("  Status options: Active | Suspended | Inactive | (leave blank to keep)")
    new_status = input("  New Status: ").strip() or rows[0]['status']
    run_write("UPDATE MEMBER SET membership_type=?, status=? WHERE member_id=?",
              (new_type, new_status, mid))
    print("  ✅ Member updated.")
    press_enter()

def delete_member():
    print_header("Delete Member")
    mid = input_required("  Member ID to delete: ")
    rows = run_query("SELECT first_name, last_name FROM MEMBER WHERE member_id=?", (mid,))
    if not rows:
        print("  ❌ Member not found."); press_enter(); return
    name = rows[0]['first_name'] + ' ' + rows[0]['last_name']
    confirm = input(f"  Delete '{name}'? This will remove all linked data. (yes/no): ").strip().lower()
    if confirm == "yes":
        run_write("DELETE FROM MEMBER WHERE member_id=?", (mid,))
        print("  ✅ Member deleted.")
    else:
        print("  Cancelled.")
    press_enter()

# ══════════════════════════════════════════════
# ───── VEHICLE CRUD ────────────────────────
# ══════════════════════════════════════════════

def vehicle_menu():
    while True:
        print_header("🚗 VEHICLE MANAGEMENT")
        print("  1. View All Vehicles")
        print("  2. View Available Vehicles at a Hub")
        print("  3. Add New Vehicle")
        print("  4. Update Vehicle Status")
        print("  5. Retire a Vehicle")
        print("  0. Back")
        choice = input("\n  Choice: ").strip()
        if choice == "1": view_vehicles()
        elif choice == "2": available_at_hub()
        elif choice == "3": add_vehicle()
        elif choice == "4": update_vehicle_status()
        elif choice == "5": retire_vehicle()
        elif choice == "0": break

def view_vehicles():
    print_header("All Vehicles")
    rows = run_query("""
        SELECT v.vehicle_id, v.make, v.model, v.year, v.vehicle_type,
               v.license_plate, v.status, h.name AS hub
        FROM VEHICLE v LEFT JOIN HUB h ON v.hub_id = h.hub_id
        ORDER BY v.vehicle_id
    """)
    print_table(rows)
    press_enter()

def available_at_hub():
    print_header("Available Vehicles at Hub")
    hubs = run_query("SELECT hub_id, name FROM HUB ORDER BY hub_id")
    print_table(hubs)
    hub_id = input_required("  Enter Hub ID: ")
    rows = run_query("""
        SELECT vehicle_id, make, model, year, vehicle_type, fuel_type,
               seating_cap, mileage, is_restricted
        FROM VEHICLE
        WHERE hub_id = ? AND status = 'Available'
    """, (hub_id,))
    print_table(rows)
    press_enter()

def add_vehicle():
    print_header("Add New Vehicle")
    make  = input_required("  Make: ")
    model = input_required("  Model: ")
    year  = input_required("  Year: ")
    color = input("  Color: ").strip() or None
    plate = input_required("  License Plate: ")
    print("  Types: Sedan | SUV | Electric Scooter | Cargo Van | Electric Bike")
    vtype = input_required("  Vehicle Type: ")
    print("  Fuel: Gasoline | Electric | Hybrid")
    fuel  = input_required("  Fuel Type: ")
    seats = input("  Seating Capacity: ").strip() or None
    restricted = input("  Restricted? (y/n): ").strip().lower() == 'y'
    hubs  = run_query("SELECT hub_id, name FROM HUB ORDER BY hub_id")
    print_table(hubs)
    hub_id = input_required("  Hub ID: ")

    vid = run_write("""
        INSERT INTO VEHICLE
        (make, model, year, color, license_plate, vehicle_type, fuel_type,
         seating_cap, mileage, status, is_restricted, hub_id)
        VALUES (?,?,?,?,?,?,?,?,0,'Available',?,?)
    """, (make, model, year, color, plate, vtype, fuel, seats, restricted, hub_id))
    print(f"\n  ✅ Vehicle added! Vehicle ID = {vid}")
    press_enter()

def update_vehicle_status():
    print_header("Update Vehicle Status")
    vid = input_required("  Vehicle ID: ")
    rows = run_query("SELECT status FROM VEHICLE WHERE vehicle_id=?", (vid,))
    if not rows:
        print("  ❌ Vehicle not found."); press_enter(); return
    print(f"  Current status: {rows[0]['status']}")
    print("  Options: Available | Checked Out | Maintenance | Retired")
    new_status = input_required("  New Status: ")
    run_write("UPDATE VEHICLE SET status=? WHERE vehicle_id=?", (new_status, vid))
    print("  ✅ Vehicle status updated.")
    press_enter()

def retire_vehicle():
    print_header("Retire Vehicle")
    vid = input_required("  Vehicle ID to retire: ")
    confirm = input(f"  Retire vehicle {vid}? (yes/no): ").strip().lower()
    if confirm == 'yes':
        run_write("UPDATE VEHICLE SET status='Retired' WHERE vehicle_id=?", (vid,))
        print("  ✅ Vehicle retired.")
    else:
        print("  Cancelled.")
    press_enter()

# ══════════════════════════════════════════════
# ───── RESERVATION CRUD ────────────────────
# ══════════════════════════════════════════════

def reservation_menu():
    while True:
        print_header("📋 RESERVATION MANAGEMENT")
        print("  1. View All Reservations")
        print("  2. View Reservations by Member")
        print("  3. Create New Reservation")
        print("  4. Complete a Reservation (Return)")
        print("  5. Cancel a Reservation")
        print("  6. View Overdue Reservations")
        print("  0. Back")
        choice = input("\n  Choice: ").strip()
        if choice == "1": view_reservations()
        elif choice == "2": reservations_by_member()
        elif choice == "3": create_reservation()
        elif choice == "4": complete_reservation()
        elif choice == "5": cancel_reservation()
        elif choice == "6": view_overdue()
        elif choice == "0": break

def view_reservations():
    print_header("All Reservations")
    rows = run_query("""
        SELECT r.reservation_id,
               m.first_name || ' ' || m.last_name AS member,
               v.make || ' ' || v.model AS vehicle,
               r.scheduled_pickup_time, r.scheduled_return_time,
               r.status, r.late_fee
        FROM RESERVATION r
        JOIN MEMBER m ON r.member_id = m.member_id
        JOIN VEHICLE v ON r.vehicle_id = v.vehicle_id
        ORDER BY r.reservation_id DESC
    """)
    print_table(rows)
    press_enter()

def reservations_by_member():
    print_header("Reservations by Member")
    mid = input_required("  Member ID: ")
    rows = run_query("""
        SELECT r.reservation_id,
               v.make || ' ' || v.model AS vehicle,
               r.scheduled_pickup_time, r.scheduled_return_time,
               r.actual_return_time, r.status, r.late_fee
        FROM RESERVATION r
        JOIN VEHICLE v ON r.vehicle_id = v.vehicle_id
        WHERE r.member_id = ?
        ORDER BY r.scheduled_pickup_time DESC
    """, (mid,))
    print_table(rows)
    press_enter()

def create_reservation():
    print_header("Create New Reservation")
    mid = input_required("  Member ID: ")
    member_check = run_query("SELECT status FROM MEMBER WHERE member_id=?", (mid,))
    if not member_check:
        print("  ❌ Member not found."); press_enter(); return
    if member_check[0]['status'] == 'Suspended':
        print("  ❌ Member is suspended and cannot make reservations."); press_enter(); return

    hubs = run_query("SELECT hub_id, name FROM HUB ORDER BY hub_id")
    print_table(hubs)
    hub_id = input_required("  Pickup Hub ID: ")

    vehicles = run_query("""
        SELECT vehicle_id, make, model, vehicle_type, fuel_type
        FROM VEHICLE WHERE hub_id=? AND status='Available'
    """, (hub_id,))
    if not vehicles:
        print("  ❌ No available vehicles at this hub."); press_enter(); return
    print_table(vehicles)
    vid = input_required("  Vehicle ID: ")

    pickup_t = input_required("  Scheduled Pickup (YYYY-MM-DD HH:MM): ")
    return_t = input_required("  Scheduled Return (YYYY-MM-DD HH:MM): ")

    rid = run_write("""
        INSERT INTO RESERVATION
        (member_id, vehicle_id, pickup_hub_id, scheduled_pickup_time,
         scheduled_return_time, status)
        VALUES (?,?,?,?,?,'Pending')
    """, (mid, vid, hub_id, pickup_t, return_t))
    run_write("UPDATE VEHICLE SET status='Checked Out' WHERE vehicle_id=?", (vid,))
    print(f"\n  ✅ Reservation created! Reservation ID = {rid}")
    press_enter()

def complete_reservation():
    print_header("Complete Reservation (Return Vehicle)")
    rid = input_required("  Reservation ID: ")
    rows = run_query("""
        SELECT r.*, v.mileage AS cur_mileage
        FROM RESERVATION r
        JOIN VEHICLE v ON r.vehicle_id = v.vehicle_id
        WHERE r.reservation_id=?
    """, (rid,))
    if not rows:
        print("  ❌ Reservation not found."); press_enter(); return

    r = rows[0]
    print(f"  Scheduled return: {r['scheduled_return_time']}")
    return_hub = input_required("  Return Hub ID: ")
    ret_time   = input_required("  Actual Return Time (YYYY-MM-DD HH:MM): ")
    ret_odo    = input_required("  Return Odometer Reading: ")

    # Compute late fee (simple: $15 per hour late)
    sched = datetime.strptime(r['scheduled_return_time'], "%Y-%m-%d %H:%M")
    actual = datetime.strptime(ret_time, "%Y-%m-%d %H:%M")
    late_fee = 0.0
    if actual > sched:
        hours_late = (actual - sched).total_seconds() / 3600
        late_fee = round(hours_late * 15.0, 2)
        print(f"  ⚠ Late return! Fee: ${late_fee:.2f}")

    status = 'Late' if late_fee > 0 else 'Completed'
    run_write("""
        UPDATE RESERVATION
        SET actual_return_time=?, return_odometer=?,
            return_hub_id=?, late_fee=?, status=?
        WHERE reservation_id=?
    """, (ret_time, ret_odo, return_hub, late_fee, status, rid))
    run_write("UPDATE VEHICLE SET status='Available', hub_id=?, mileage=? WHERE vehicle_id=?",
              (return_hub, ret_odo, r['vehicle_id']))
    print(f"  ✅ Reservation completed. Status: {status}")
    press_enter()

def cancel_reservation():
    print_header("Cancel Reservation")
    rid = input_required("  Reservation ID: ")
    rows = run_query("SELECT status, vehicle_id FROM RESERVATION WHERE reservation_id=?", (rid,))
    if not rows:
        print("  ❌ Not found."); press_enter(); return
    if rows[0]['status'] != 'Pending':
        print(f"  ❌ Cannot cancel – status is '{rows[0]['status']}'."); press_enter(); return
    run_write("DELETE FROM RESERVATION WHERE reservation_id=?", (rid,))
    run_write("UPDATE VEHICLE SET status='Available' WHERE vehicle_id=?", (rows[0]['vehicle_id'],))
    print("  ✅ Reservation cancelled.")
    press_enter()

def view_overdue():
    print_header("Overdue Reservations")
    rows = run_query("""
        SELECT r.reservation_id,
               m.first_name || ' ' || m.last_name AS member_name,
               m.email, v.license_plate,
               r.scheduled_return_time,
               ROUND((JULIANDAY('now') - JULIANDAY(r.scheduled_return_time)) * 24, 1) AS hours_overdue
        FROM RESERVATION r
        JOIN MEMBER m ON r.member_id = m.member_id
        JOIN VEHICLE v ON r.vehicle_id = v.vehicle_id
        WHERE r.status = 'Active'
          AND r.scheduled_return_time < DATETIME('now')
        ORDER BY hours_overdue DESC
    """)
    print_table(rows)
    press_enter()

# ══════════════════════════════════════════════
# ───── MAINTENANCE CRUD ────────────────────
# ══════════════════════════════════════════════

def maintenance_menu():
    while True:
        print_header("🔧 MAINTENANCE MANAGEMENT")
        print("  1. View All Maintenance Records")
        print("  2. Add Maintenance Record")
        print("  3. Vehicles Overdue for Maintenance")
        print("  0. Back")
        choice = input("\n  Choice: ").strip()
        if choice == "1": view_maintenance()
        elif choice == "2": add_maintenance()
        elif choice == "3": overdue_maintenance()
        elif choice == "0": break

def view_maintenance():
    print_header("Maintenance Records")
    rows = run_query("""
        SELECT m.maintenance_id,
               v.make || ' ' || v.model AS vehicle,
               s.first_name || ' ' || s.last_name AS technician,
               m.maintenance_date, m.description, m.cost
        FROM MAINTENANCE m
        JOIN VEHICLE v ON m.vehicle_id = v.vehicle_id
        JOIN STAFF s ON m.employee_id = s.employee_id
        ORDER BY m.maintenance_date DESC
    """)
    print_table(rows)
    press_enter()

def add_maintenance():
    print_header("Add Maintenance Record")
    vid  = input_required("  Vehicle ID: ")
    run_write("UPDATE VEHICLE SET status='Maintenance' WHERE vehicle_id=? AND status='Available'", (vid,))
    eid  = input_required("  Technician Employee ID: ")
    date = input("  Date (YYYY-MM-DD) [today]: ").strip() or datetime.now().strftime("%Y-%m-%d")
    desc = input_required("  Description: ")
    cost = input_required("  Cost ($): ")
    mid  = run_write("""
        INSERT INTO MAINTENANCE (vehicle_id, employee_id, maintenance_date, description, cost)
        VALUES (?,?,?,?,?)
    """, (vid, eid, date, desc, cost))
    print(f"  ✅ Maintenance record added! ID = {mid}")
    press_enter()

def overdue_maintenance():
    print_header("Vehicles Overdue for Maintenance (>3 months)")
    rows = run_query("""
        SELECT v.vehicle_id, v.make, v.model, v.license_plate, v.status,
               MAX(m.maintenance_date) AS last_service
        FROM VEHICLE v
        LEFT JOIN MAINTENANCE m ON v.vehicle_id = m.vehicle_id
        WHERE v.status != 'Retired'
        GROUP BY v.vehicle_id
        HAVING last_service IS NULL
            OR last_service < DATE('now', '-3 months')
        ORDER BY last_service ASC
    """)
    print_table(rows)
    press_enter()

# ══════════════════════════════════════════════
# ───── INCIDENT CRUD ───────────────────────
# ══════════════════════════════════════════════

def incident_menu():
    while True:
        print_header("⚠  INCIDENT MANAGEMENT")
        print("  1. View All Incidents")
        print("  2. File New Incident Report")
        print("  3. Mark Incident as Resolved")
        print("  0. Back")
        choice = input("\n  Choice: ").strip()
        if choice == "1": view_incidents()
        elif choice == "2": file_incident()
        elif choice == "3": resolve_incident()
        elif choice == "0": break

def view_incidents():
    print_header("All Incidents")
    rows = run_query("""
        SELECT i.incident_id,
               m.first_name || ' ' || m.last_name AS reported_by,
               i.severity, i.date_reported, i.status,
               i.description
        FROM INCIDENT i
        JOIN MEMBER m ON i.member_id = m.member_id
        ORDER BY i.date_reported DESC
    """)
    print_table(rows)
    press_enter()

def file_incident():
    print_header("File Incident Report")
    rid  = input_required("  Reservation ID: ")
    mid  = input_required("  Member ID: ")
    desc = input_required("  Description: ")
    print("  Severity: Minor | Moderate | Severe")
    sev  = input_required("  Severity: ")
    date = datetime.now().strftime("%Y-%m-%d")
    iid  = run_write("""
        INSERT INTO INCIDENT (reservation_id, member_id, description, severity, date_reported, status)
        VALUES (?,?,?,?,?,'Open')
    """, (rid, mid, desc, sev, date))
    print(f"  ✅ Incident filed! Incident ID = {iid}")
    press_enter()

def resolve_incident():
    print_header("Resolve Incident")
    iid = input_required("  Incident ID: ")
    eid = input_required("  Reviewing Staff Employee ID: ")
    run_write("UPDATE INCIDENT SET status='Resolved', reviewed_by=? WHERE incident_id=?", (eid, iid))
    print("  ✅ Incident marked as resolved.")
    press_enter()

# ══════════════════════════════════════════════
# ───── REPORTS ─────────────────────────────
# ══════════════════════════════════════════════

def reports_menu():
    while True:
        print_header("📊 REPORTS & ANALYTICS")
        print("  1. Fleet Utilization Report")
        print("  2. Revenue by Membership Tier")
        print("  3. Hub Popularity Report")
        print("  4. Maintenance Cost per Vehicle")
        print("  5. Member Activity Report")
        print("  6. Top 10 Most-Used Vehicles")
        print("  7. Export Full Report to TXT")
        print("  0. Back")
        choice = input("\n  Choice: ").strip()
        if choice == "1": report_fleet()
        elif choice == "2": report_revenue()
        elif choice == "3": report_hubs()
        elif choice == "4": report_maintenance_cost()
        elif choice == "5": report_members()
        elif choice == "6": report_top_vehicles()
        elif choice == "7": export_report()
        elif choice == "0": break

def report_fleet():
    print_header("Fleet Utilization Report")
    rows = run_query("""
        SELECT vehicle_type,
               COUNT(*) AS total,
               SUM(CASE WHEN status='Checked Out' THEN 1 ELSE 0 END) AS checked_out,
               SUM(CASE WHEN status='Available'   THEN 1 ELSE 0 END) AS available,
               SUM(CASE WHEN status='Maintenance' THEN 1 ELSE 0 END) AS in_maintenance,
               ROUND(100.0 * SUM(CASE WHEN status='Checked Out' THEN 1 ELSE 0 END)/COUNT(*),1) AS util_pct
        FROM VEHICLE WHERE status != 'Retired'
        GROUP BY vehicle_type ORDER BY util_pct DESC
    """)
    print_table(rows)
    press_enter()

def report_revenue():
    print_header("Revenue by Membership Tier")
    rows = run_query("""
        SELECT m.membership_type,
               COUNT(DISTINCT m.member_id) AS members,
               COUNT(r.reservation_id) AS trips,
               COALESCE(SUM(r.late_fee),0) AS late_fee_revenue
        FROM MEMBER m
        LEFT JOIN RESERVATION r ON m.member_id = r.member_id
        GROUP BY m.membership_type
    """)
    print_table(rows)
    press_enter()

def report_hubs():
    print_header("Hub Popularity Report")
    rows = run_query("""
        SELECT h.name, COUNT(r.reservation_id) AS pickups,
               h.total_spots, h.available_spots
        FROM HUB h
        LEFT JOIN RESERVATION r ON h.hub_id = r.pickup_hub_id
        GROUP BY h.hub_id ORDER BY pickups DESC
    """)
    print_table(rows)
    press_enter()

def report_maintenance_cost():
    print_header("Maintenance Cost per Vehicle (past 12 months)")
    rows = run_query("""
        SELECT v.vehicle_id, v.make || ' ' || v.model AS vehicle,
               COUNT(m.maintenance_id) AS services,
               COALESCE(SUM(m.cost),0) AS total_cost
        FROM VEHICLE v
        LEFT JOIN MAINTENANCE m ON v.vehicle_id = m.vehicle_id
          AND m.maintenance_date >= DATE('now','-1 year')
        GROUP BY v.vehicle_id ORDER BY total_cost DESC
    """)
    print_table(rows)
    press_enter()

def report_members():
    print_header("Member Activity Report")
    rows = run_query("""
        SELECT m.member_id,
               m.first_name || ' ' || m.last_name AS name,
               m.membership_type,
               COUNT(r.reservation_id) AS trips,
               COALESCE(SUM(r.late_fee),0) AS total_fines,
               m.status
        FROM MEMBER m
        LEFT JOIN RESERVATION r ON m.member_id = r.member_id
        GROUP BY m.member_id ORDER BY trips DESC
    """)
    print_table(rows)
    press_enter()

def report_top_vehicles():
    print_header("Top 10 Most-Used Vehicles")
    rows = run_query("""
        SELECT v.vehicle_id, v.make || ' ' || v.model AS vehicle,
               v.vehicle_type, COUNT(r.reservation_id) AS trips
        FROM VEHICLE v
        LEFT JOIN RESERVATION r ON v.vehicle_id = r.vehicle_id
        GROUP BY v.vehicle_id ORDER BY trips DESC LIMIT 10
    """)
    print_table(rows)
    press_enter()

def export_report():
    """Generate a full text report and save it to a file."""
    print_header("Exporting Full Report...")
    lines = []
    lines.append("=" * 70)
    lines.append("  TECHWHEELS CAMPUS VEHICLE-SHARING SERVICE")
    lines.append(f"  Full System Report – Generated: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    lines.append("=" * 70)

    sections = [
        ("FLEET UTILIZATION", """
            SELECT vehicle_type,
                   COUNT(*) AS total,
                   SUM(CASE WHEN status='Checked Out' THEN 1 ELSE 0 END) AS checked_out,
                   SUM(CASE WHEN status='Available' THEN 1 ELSE 0 END) AS available,
                   ROUND(100.0*SUM(CASE WHEN status='Checked Out' THEN 1 ELSE 0 END)/COUNT(*),1) AS util_pct
            FROM VEHICLE WHERE status != 'Retired' GROUP BY vehicle_type ORDER BY util_pct DESC
        """),
        ("MEMBER ACTIVITY", """
            SELECT m.member_id,
                   m.first_name || ' ' || m.last_name AS name,
                   m.membership_type,
                   COUNT(r.reservation_id) AS trips,
                   COALESCE(SUM(r.late_fee),0) AS total_fines
            FROM MEMBER m LEFT JOIN RESERVATION r ON m.member_id=r.member_id
            GROUP BY m.member_id ORDER BY trips DESC
        """),
        ("HUB POPULARITY", """
            SELECT h.name, COUNT(r.reservation_id) AS pickups
            FROM HUB h LEFT JOIN RESERVATION r ON h.hub_id=r.pickup_hub_id
            GROUP BY h.hub_id ORDER BY pickups DESC
        """),
        ("MAINTENANCE COSTS (Past Year)", """
            SELECT v.make || ' ' || v.model AS vehicle,
                   COALESCE(SUM(m.cost),0) AS total_cost
            FROM VEHICLE v LEFT JOIN MAINTENANCE m ON v.vehicle_id=m.vehicle_id
              AND m.maintenance_date >= DATE('now','-1 year')
            GROUP BY v.vehicle_id ORDER BY total_cost DESC
        """),
    ]

    for title, sql in sections:
        lines.append(f"\n{'─'*50}\n  {title}\n{'─'*50}")
        rows = run_query(sql)
        if rows:
            headers = list(rows[0].keys())
            lines.append("  " + "  |  ".join(h.upper() for h in headers))
            for row in rows:
                lines.append("  " + "  |  ".join(str(v) if v is not None else "NULL" for v in row))
        else:
            lines.append("  (no data)")

    report_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "techwheels_report.txt")
    with open(report_path, "w") as f:
        f.write("\n".join(lines))
    print(f"\n  ✅ Report saved to: {report_path}")
    press_enter()

# ══════════════════════════════════════════════
# ───── MAIN MENU ───────────────────────────
# ══════════════════════════════════════════════

def main():
    if not os.path.exists(DB_PATH):
        print("\n  ⚠ Database not found. Initializing...")
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import db_setup
        db_setup.init_db()

    while True:
        clear()
        print("""
╔══════════════════════════════════════════════════════════════════╗
║       TechWheels Campus Vehicle-Sharing Service                 ║
║       Database Management System  –  CSCI 331 Phase 2          ║
╚══════════════════════════════════════════════════════════════════╝

  1. 👤  Member Management
  2. 🚗  Vehicle Management
  3. 📋  Reservation Management
  4. 🔧  Maintenance Management
  5. ⚠   Incident Management
  6. 📊  Reports & Analytics
  7. 🔄  Reset Database (reload sample data)
  0. ❌  Exit
        """)
        choice = input("  Select an option: ").strip()
        if   choice == "1": member_menu()
        elif choice == "2": vehicle_menu()
        elif choice == "3": reservation_menu()
        elif choice == "4": maintenance_menu()
        elif choice == "5": incident_menu()
        elif choice == "6": reports_menu()
        elif choice == "7":
            confirm = input("  ⚠ This will RESET all data. Type 'reset' to confirm: ").strip()
            if confirm == 'reset':
                import db_setup
                db_setup.init_db()
        elif choice == "0":
            print("\n  Goodbye!\n")
            break

if __name__ == "__main__":
    main()