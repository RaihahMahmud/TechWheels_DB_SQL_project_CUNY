"""
TechWheels – Flask Web Application

Advanced Feature: Graphical Web Interface
Student: TAHSIN NOOR | ID: 24348588SS
"""

from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import sqlite3
import os
from datetime import datetime
from functools import wraps

app = Flask(__name__)
app.secret_key = "techwheels_secret_2025"

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "techwheels.db")

# ── DB Helper ──────────────────────────────────────────────
def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def query(sql, params=()):
    conn = get_db()
    rows = [dict(r) for r in conn.execute(sql, params).fetchall()]
    conn.close()
    return rows

def execute(sql, params=()):
    conn = get_db()
    cur = conn.execute(sql, params)
    conn.commit()
    lid = cur.lastrowid
    conn.close()
    return lid

# ── Auth ───────────────────────────────────────────────────
USERS = {
    "admin": {"password": "admin123", "role": "Admin", "name": "System Admin"},
    "staff": {"password": "staff123", "role": "Staff", "name": "Hub Staff"},
}

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user" not in session:
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        data = request.json
        username = data.get("username", "")
        password = data.get("password", "")
        if username in USERS and USERS[username]["password"] == password:
            session["user"] = username
            session["role"] = USERS[username]["role"]
            session["name"] = USERS[username]["name"]
            return jsonify({"success": True, "name": USERS[username]["name"], "role": USERS[username]["role"]})
        return jsonify({"success": False, "error": "Invalid credentials"}), 401
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

@app.route("/")
@login_required
def index():
    return render_template("index.html", user=session.get("name"), role=session.get("role"))

# ── Dashboard Stats ────────────────────────────────────────
@app.route("/api/dashboard")
@login_required
def dashboard():
    stats = {
        "total_members":      query("SELECT COUNT(*) c FROM MEMBER")[0]["c"],
        "active_members":     query("SELECT COUNT(*) c FROM MEMBER WHERE status='Active'")[0]["c"],
        "total_vehicles":     query("SELECT COUNT(*) c FROM VEHICLE WHERE status!='Retired'")[0]["c"],
        "available_vehicles": query("SELECT COUNT(*) c FROM VEHICLE WHERE status='Available'")[0]["c"],
        "active_reservations":query("SELECT COUNT(*) c FROM RESERVATION WHERE status IN ('Active','Pending')")[0]["c"],
        "total_reservations": query("SELECT COUNT(*) c FROM RESERVATION")[0]["c"],
        "open_incidents":     query("SELECT COUNT(*) c FROM INCIDENT WHERE status='Open'")[0]["c"],
        "late_fee_total":     query("SELECT COALESCE(SUM(late_fee),0) c FROM RESERVATION")[0]["c"],
    }
    fleet = query("""
        SELECT vehicle_type,
               COUNT(*) total,
               SUM(CASE WHEN status='Available' THEN 1 ELSE 0 END) available,
               SUM(CASE WHEN status='Checked Out' THEN 1 ELSE 0 END) out,
               SUM(CASE WHEN status='Maintenance' THEN 1 ELSE 0 END) maint
        FROM VEHICLE WHERE status!='Retired' GROUP BY vehicle_type
    """)
    recent = query("""
        SELECT r.reservation_id,
               m.first_name || ' ' || m.last_name member_name,
               v.make || ' ' || v.model vehicle,
               r.scheduled_pickup_time, r.status
        FROM RESERVATION r
        JOIN MEMBER m ON r.member_id=m.member_id
        JOIN VEHICLE v ON r.vehicle_id=v.vehicle_id
        ORDER BY r.reservation_id DESC LIMIT 5
    """)
    hub_activity = query("""
        SELECT h.name, COUNT(r.reservation_id) pickups
        FROM HUB h LEFT JOIN RESERVATION r ON h.hub_id=r.pickup_hub_id
        GROUP BY h.hub_id ORDER BY pickups DESC LIMIT 6
    """)
    return jsonify({"stats": stats, "fleet": fleet, "recent": recent, "hub_activity": hub_activity})

# ── Members ────────────────────────────────────────────────
@app.route("/api/members")
@login_required
def members():
    search = request.args.get("search", "")
    mtype  = request.args.get("type", "")
    status = request.args.get("status", "")
    sql = """
        SELECT m.member_id, m.cuny_id,
               m.first_name || ' ' || m.last_name name,
               m.email, m.phone, m.membership_type, m.status,
               mc.expiration_date card_expiry
        FROM MEMBER m
        LEFT JOIN MEMBERSHIP_CARD mc ON m.member_id=mc.member_id
        WHERE 1=1
    """
    params = []
    if search:
        sql += " AND (m.first_name||' '||m.last_name LIKE ? OR m.email LIKE ? OR m.cuny_id LIKE ?)"
        params += [f"%{search}%", f"%{search}%", f"%{search}%"]
    if mtype:
        sql += " AND m.membership_type=?"
        params.append(mtype)
    if status:
        sql += " AND m.status=?"
        params.append(status)
    sql += " ORDER BY m.member_id DESC"
    return jsonify(query(sql, params))

@app.route("/api/members/<int:mid>")
@login_required
def member_detail(mid):
    m = query("SELECT * FROM MEMBER WHERE member_id=?", (mid,))
    if not m: return jsonify({"error": "Not found"}), 404
    reservations = query("""
        SELECT r.reservation_id, v.make||' '||v.model vehicle,
               r.scheduled_pickup_time, r.status, r.late_fee
        FROM RESERVATION r JOIN VEHICLE v ON r.vehicle_id=v.vehicle_id
        WHERE r.member_id=? ORDER BY r.reservation_id DESC LIMIT 10
    """, (mid,))
    return jsonify({"member": m[0], "reservations": reservations})

@app.route("/api/members", methods=["POST"])
@login_required
def add_member():
    d = request.json
    mid = execute("""
        INSERT INTO MEMBER (cuny_id,first_name,middle_name,last_name,email,phone,
                            address,license_number,license_expiry,membership_type,status)
        VALUES (?,?,?,?,?,?,?,?,?,'Basic','Active')
    """, (d["cuny_id"], d["first_name"], d.get("middle_name"),
          d["last_name"], d["email"], d.get("phone"),
          d.get("address"), d.get("license_number"), d.get("license_expiry")))
    today = datetime.now().strftime("%Y-%m-%d")
    import datetime as dt
    exp = dt.date.today().replace(year=dt.date.today().year + 2).strftime("%Y-%m-%d")
    execute("INSERT INTO MEMBERSHIP_CARD (member_id,issue_date,expiration_date) VALUES (?,?,?)",
            (mid, today, exp))
    return jsonify({"success": True, "member_id": mid})

@app.route("/api/members/<int:mid>", methods=["PUT"])
@login_required
def update_member(mid):
    d = request.json
    execute("UPDATE MEMBER SET membership_type=?, status=? WHERE member_id=?",
            (d["membership_type"], d["status"], mid))
    return jsonify({"success": True})

@app.route("/api/members/<int:mid>", methods=["DELETE"])
@login_required
def delete_member(mid):
    execute("DELETE FROM MEMBER WHERE member_id=?", (mid,))
    return jsonify({"success": True})

# ── Vehicles ───────────────────────────────────────────────
@app.route("/api/vehicles")
@login_required
def vehicles():
    search = request.args.get("search", "")
    vtype  = request.args.get("type", "")
    status = request.args.get("status", "")
    hub    = request.args.get("hub", "")
    sql = """
        SELECT v.vehicle_id, v.make, v.model, v.year, v.color,
               v.license_plate, v.vehicle_type, v.fuel_type,
               v.mileage, v.status, v.is_restricted,
               h.name hub_name
        FROM VEHICLE v LEFT JOIN HUB h ON v.hub_id=h.hub_id
        WHERE 1=1
    """
    params = []
    if search:
        sql += " AND (v.make||' '||v.model LIKE ? OR v.license_plate LIKE ?)"
        params += [f"%{search}%", f"%{search}%"]
    if vtype:   sql += " AND v.vehicle_type=?";  params.append(vtype)
    if status:  sql += " AND v.status=?";        params.append(status)
    if hub:     sql += " AND v.hub_id=?";        params.append(hub)
    sql += " ORDER BY v.vehicle_id DESC"
    return jsonify(query(sql, params))

@app.route("/api/vehicles", methods=["POST"])
@login_required
def add_vehicle():
    d = request.json
    vid = execute("""
        INSERT INTO VEHICLE (make,model,year,color,license_plate,vehicle_type,
                             fuel_type,seating_cap,mileage,status,is_restricted,hub_id)
        VALUES (?,?,?,?,?,?,?,?,0,'Available',?,?)
    """, (d["make"], d["model"], d["year"], d.get("color"), d["license_plate"],
          d["vehicle_type"], d["fuel_type"], d.get("seating_cap"),
          1 if d.get("is_restricted") else 0, d["hub_id"]))
    return jsonify({"success": True, "vehicle_id": vid})

@app.route("/api/vehicles/<int:vid>", methods=["PUT"])
@login_required
def update_vehicle(vid):
    d = request.json
    execute("UPDATE VEHICLE SET status=? WHERE vehicle_id=?", (d["status"], vid))
    return jsonify({"success": True})

@app.route("/api/vehicles/<int:vid>", methods=["DELETE"])
@login_required
def retire_vehicle(vid):
    execute("UPDATE VEHICLE SET status='Retired' WHERE vehicle_id=?", (vid,))
    return jsonify({"success": True})

# ── Reservations ───────────────────────────────────────────
@app.route("/api/reservations")
@login_required
def reservations():
    status = request.args.get("status", "")
    sql = """
        SELECT r.reservation_id,
               m.first_name||' '||m.last_name member_name,
               v.make||' '||v.model vehicle, v.license_plate,
               h.name pickup_hub, r.scheduled_pickup_time,
               r.scheduled_return_time, r.actual_return_time,
               r.status, r.late_fee
        FROM RESERVATION r
        JOIN MEMBER m ON r.member_id=m.member_id
        JOIN VEHICLE v ON r.vehicle_id=v.vehicle_id
        JOIN HUB h ON r.pickup_hub_id=h.hub_id
        WHERE 1=1
    """
    params = []
    if status: sql += " AND r.status=?"; params.append(status)
    sql += " ORDER BY r.reservation_id DESC"
    return jsonify(query(sql, params))

@app.route("/api/reservations", methods=["POST"])
@login_required
def create_reservation():
    d = request.json
    member = query("SELECT status FROM MEMBER WHERE member_id=?", (d["member_id"],))
    if not member: return jsonify({"error": "Member not found"}), 404
    if member[0]["status"] == "Suspended":
        return jsonify({"error": "Member is suspended"}), 400
    rid = execute("""
        INSERT INTO RESERVATION
        (member_id,vehicle_id,pickup_hub_id,scheduled_pickup_time,
         scheduled_return_time,status)
        VALUES (?,?,?,?,?,'Pending')
    """, (d["member_id"], d["vehicle_id"], d["pickup_hub_id"],
          d["scheduled_pickup_time"], d["scheduled_return_time"]))
    execute("UPDATE VEHICLE SET status='Checked Out' WHERE vehicle_id=?", (d["vehicle_id"],))
    return jsonify({"success": True, "reservation_id": rid})

@app.route("/api/reservations/<int:rid>/complete", methods=["PUT"])
@login_required
def complete_reservation(rid):
    d = request.json
    r = query("SELECT * FROM RESERVATION WHERE reservation_id=?", (rid,))
    if not r: return jsonify({"error": "Not found"}), 404
    sched  = datetime.strptime(r[0]["scheduled_return_time"], "%Y-%m-%d %H:%M")
    actual = datetime.strptime(d["actual_return_time"], "%Y-%m-%d %H:%M")
    late_fee = max(0, round((actual - sched).total_seconds() / 3600 * 15, 2)) if actual > sched else 0
    status = "Late" if late_fee > 0 else "Completed"
    execute("""
        UPDATE RESERVATION SET actual_return_time=?,return_odometer=?,
        return_hub_id=?,late_fee=?,status=? WHERE reservation_id=?
    """, (d["actual_return_time"], d["return_odometer"], d["return_hub_id"], late_fee, status, rid))
    execute("UPDATE VEHICLE SET status='Available',hub_id=?,mileage=? WHERE vehicle_id=?",
            (d["return_hub_id"], d["return_odometer"], r[0]["vehicle_id"]))
    return jsonify({"success": True, "late_fee": late_fee, "status": status})

@app.route("/api/reservations/<int:rid>", methods=["DELETE"])
@login_required
def cancel_reservation(rid):
    r = query("SELECT vehicle_id, status FROM RESERVATION WHERE reservation_id=?", (rid,))
    if not r: return jsonify({"error": "Not found"}), 404
    if r[0]["status"] != "Pending":
        return jsonify({"error": "Only Pending reservations can be cancelled"}), 400
    execute("DELETE FROM RESERVATION WHERE reservation_id=?", (rid,))
    execute("UPDATE VEHICLE SET status='Available' WHERE vehicle_id=?", (r[0]["vehicle_id"],))
    return jsonify({"success": True})

# ── Maintenance ────────────────────────────────────────────
@app.route("/api/maintenance")
@login_required
def maintenance():
    return jsonify(query("""
        SELECT m.maintenance_id,
               v.make||' '||v.model vehicle, v.license_plate,
               s.first_name||' '||s.last_name technician,
               m.maintenance_date, m.description, m.cost
        FROM MAINTENANCE m
        JOIN VEHICLE v ON m.vehicle_id=v.vehicle_id
        JOIN STAFF s ON m.employee_id=s.employee_id
        ORDER BY m.maintenance_date DESC
    """))

@app.route("/api/maintenance", methods=["POST"])
@login_required
def add_maintenance():
    d = request.json
    mid = execute("""
        INSERT INTO MAINTENANCE (vehicle_id,employee_id,maintenance_date,description,cost)
        VALUES (?,?,?,?,?)
    """, (d["vehicle_id"], d["employee_id"],
          d.get("maintenance_date", datetime.now().strftime("%Y-%m-%d")),
          d["description"], d["cost"]))
    execute("UPDATE VEHICLE SET status='Maintenance' WHERE vehicle_id=? AND status='Available'",
            (d["vehicle_id"],))
    return jsonify({"success": True, "maintenance_id": mid})

# ── Incidents ──────────────────────────────────────────────
@app.route("/api/incidents")
@login_required
def incidents():
    return jsonify(query("""
        SELECT i.incident_id,
               m.first_name||' '||m.last_name member_name,
               i.severity, i.date_reported, i.status, i.description
        FROM INCIDENT i JOIN MEMBER m ON i.member_id=m.member_id
        ORDER BY i.date_reported DESC
    """))

@app.route("/api/incidents", methods=["POST"])
@login_required
def add_incident():
    d = request.json
    iid = execute("""
        INSERT INTO INCIDENT (reservation_id,member_id,description,severity,date_reported,status)
        VALUES (?,?,?,?,?,'Open')
    """, (d["reservation_id"], d["member_id"], d["description"],
          d["severity"], datetime.now().strftime("%Y-%m-%d")))
    return jsonify({"success": True, "incident_id": iid})

@app.route("/api/incidents/<int:iid>/resolve", methods=["PUT"])
@login_required
def resolve_incident(iid):
    d = request.json
    execute("UPDATE INCIDENT SET status='Resolved', reviewed_by=? WHERE incident_id=?",
            (d["employee_id"], iid))
    return jsonify({"success": True})

# ── Reports ────────────────────────────────────────────────
@app.route("/api/reports/fleet")
@login_required
def report_fleet():
    return jsonify(query("""
        SELECT vehicle_type,
               COUNT(*) total,
               SUM(CASE WHEN status='Available' THEN 1 ELSE 0 END) available,
               SUM(CASE WHEN status='Checked Out' THEN 1 ELSE 0 END) checked_out,
               SUM(CASE WHEN status='Maintenance' THEN 1 ELSE 0 END) in_maintenance,
               ROUND(100.0*SUM(CASE WHEN status='Checked Out' THEN 1 ELSE 0 END)/COUNT(*),1) util_pct
        FROM VEHICLE WHERE status!='Retired' GROUP BY vehicle_type ORDER BY util_pct DESC
    """))

@app.route("/api/reports/revenue")
@login_required
def report_revenue():
    return jsonify(query("""
        SELECT m.membership_type,
               COUNT(DISTINCT m.member_id) members,
               COUNT(r.reservation_id) trips,
               COALESCE(SUM(r.late_fee),0) late_fees
        FROM MEMBER m LEFT JOIN RESERVATION r ON m.member_id=r.member_id
        GROUP BY m.membership_type
    """))

@app.route("/api/reports/maintenance_cost")
@login_required
def report_maintenance_cost():
    return jsonify(query("""
        SELECT v.make||' '||v.model vehicle, v.vehicle_type,
               COUNT(m.maintenance_id) services,
               COALESCE(SUM(m.cost),0) total_cost
        FROM VEHICLE v LEFT JOIN MAINTENANCE m ON v.vehicle_id=m.vehicle_id
          AND m.maintenance_date >= DATE('now','-1 year')
        GROUP BY v.vehicle_id ORDER BY total_cost DESC LIMIT 10
    """))

@app.route("/api/reports/member_activity")
@login_required
def report_member_activity():
    return jsonify(query("""
        SELECT m.first_name||' '||m.last_name name, m.membership_type,
               COUNT(r.reservation_id) trips,
               COALESCE(SUM(r.late_fee),0) fines, m.status
        FROM MEMBER m LEFT JOIN RESERVATION r ON m.member_id=r.member_id
        GROUP BY m.member_id ORDER BY trips DESC
    """))

# ── Lookup helpers ─────────────────────────────────────────
@app.route("/api/hubs")
@login_required
def hubs():
    return jsonify(query("SELECT hub_id, name, available_spots FROM HUB ORDER BY hub_id"))

@app.route("/api/staff")
@login_required
def staff():
    return jsonify(query("SELECT employee_id, first_name||' '||last_name name, role FROM STAFF"))

if __name__ == "__main__":
    print("\n🚗 TechWheels Web App starting...")
    print("   Open http://127.0.0.1:5000 in your browser")
    print("   Login: admin / admin123  or  staff / staff123\n")
    app.run(debug=True, port=5000)