import os
import random
import json
from pathlib import Path
import sqlite3
import database

DB_PATH = Path("waste_system.db")

def main():
    if DB_PATH.exists():
        os.remove(DB_PATH)

    database.init_db()
    conn = database._get_conn()
    cur = conn.cursor()

    # 1. USERS
    areas = ["Adyar", "OMR", "Velachery", "T-Nagar", "Guindy", "Mylapore"]
    for i in range(1, 51):
        eco_id = f"ECO_USR_{i:04d}"
        a = round(random.uniform(0.5, 2.0), 2)
        wb = round(random.uniform(105, 5000), 2) 
        pb = round(random.uniform(10, 90), 2) 
        esg = json.dumps({"co2": round(random.uniform(10,500),1), "trees": round(random.uniform(0,10),2)})
        loc = f"{random.choice(areas)}, Sector {random.randint(1,15)}"
        
        cur.execute("""INSERT INTO users (eco_id, name, reliability, wallet_balance, pending_balance, esg_stats, location) 
                       VALUES (?, ?, ?, ?, ?, ?, ?)""", 
                    (eco_id, f"User {i}", a, wb, pb, esg, loc))

    # 2. DRIVERS
    for i in range(1, 21):
        emp_id = f"DRV_{i:03d}"
        stat = random.choices(['ONLINE', 'BUSY', 'OFFLINE'], weights=[50, 30, 20])[0]
        hse = random.randint(10, 85) 
        geo = random.choice(areas)
        comm = round(random.uniform(1000, 5000), 2)
        
        cur.execute("""INSERT INTO drivers (employee_id, name, status, geofence_id, fatigue_score, commission_wallet)
                       VALUES (?, ?, ?, ?, ?, ?)""",
                    (emp_id, f"Logistics Exec {i}", stat, geo, hse, comm))

    # 3. INDUSTRY ORDERS (Mixed Long/Spot)
    materials = ["Plastic", "Metal", "Glass", "Paper", "Cardboard"]
    for i in range(1, 15):
        org = f"Industrial Corp {i}"
        mat = random.choice(materials)
        goal = random.randint(1000, 10000)
        pm = random.choice(["NETBANKING", "CHEQUE"])
        ort = random.choice(["LONG_TERM", "SPOT_BID"])
        irn = f"IRN-{org[:3].upper()}-{goal}-V3"
        cur.execute("""INSERT INTO industry_orders (org_name, material, tonnage_goal, order_type, payment_method, rcm_flag, gst_irn, escrow_status)
                       VALUES (?, ?, ?, ?, ?, 1, ?, 'FUNDS_LOCKED')""",
                    (org, mat, goal, ort, pm, irn))

    # 4. INVENTORY
    for mat in materials + ['Organic']:
        cur.execute("UPDATE inventory SET current_stock_kg = ? WHERE material_type = ?", (random.randint(2000, 8000), mat))

    # 5. PICKUPS (200 Logs)
    for i in range(200):
        uid = random.randint(1, 50)
        did = random.randint(1, 20)
        stat = "COMPLETED" if i > 10 else "PENDING_BATCH"
        mass = round(random.uniform(0.5, 30.0), 1)
        fraud = 1 if mass > 25.0 else 0
        bt = random.choice([1, 1, 1, 0]) 
        mat = random.choice(materials + ['Organic'])
        c = round(random.uniform(0.5, 0.99), 2)
        
        cur.execute("""INSERT INTO pickups (user_id, employee_logger_id, status, mass, material, purity_index, payout_status, weight_lock_status, fraud_flag)
                       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                    (uid, did, stat, mass, mat, c, "COMPLETED" if stat=="COMPLETED" else "PENDING", bt, fraud))

    # 6. HSE LOGS
    for i in range(50):
        did = f"DRV_{random.randint(1,20):03d}"
        ev = random.choice(["EYELID_DROOP_DETECTED", "ROUTE_DEVIATION"])
        cur.execute("INSERT INTO hse_logs (driver_employee_id, event_type, severity) VALUES (?, ?, ?)", (did, ev, random.randint(1,5)))
        
    # 7. AUDIT TRAIL
    cur.execute("INSERT INTO audit_trail (event_source, description) VALUES ('SYSTEM', 'V3 Initialization Complete')")

    conn.commit()
    conn.close()

if __name__ == "__main__":
    main()
