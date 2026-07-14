"""
seed_data.py
Rich data seeding for Waste Management System Demo.
Generates realistic trend data, multiple sectors, and active operations.
"""

import database
from datetime import datetime, timedelta
import random
import os
import sqlite3
import hashlib

# Initialize database (creates tables if missing)
database.init_db()

# --- CONSTANTS ---

WASTE_TYPES = ['Organic', 'Plastic', 'Metal', 'Glass', 'Paper', 'E-waste', 'Other']

SECTORS = [
    {
        "id": "SEC_ADYAR",
        "name": "Adyar Zone",
        "polygon": [[13.0033, 80.2550], [13.0080, 80.2580], [13.0060, 80.2650], [13.0000, 80.2620]] 
    },
    {
        "id": "SEC_TNAGAR",
        "name": "T. Nagar Smart City",
        "polygon": [[13.0400, 80.2300], [13.0450, 80.2350], [13.0420, 80.2450], [13.0350, 80.2400]]
    },
    {
        "id": "SEC_OMR",
        "name": "OMR IT Corridor",
        "polygon": [[12.9700, 80.2200], [12.9750, 80.2250], [12.9720, 80.2350], [12.9650, 80.2300]]
    }
]

DRIVERS_NAMES = [
    "Rajesh Kumar", "Suresh Patel", "Amit Singh", "David Wilson", "Mohammed Ali",
    "Karthik R", "Venkatesh P", "Sarah Jones", "Priya S", "Rahul Dravid",
    "Muthu Vel", "Ganesh K"
]

INCENTIVE_RATES = {
    'Organic': 4.0, 'Plastic': 8.0, 'Metal': 15.0, 
    'Glass': 5.0, 'Paper': 6.0, 'E-waste': 30.0, 'Other': 2.0
}

SELL_PRICES = {
    'Organic': 6.5, 'Plastic': 18.0, 'Metal': 25.0, 
    'Glass': 8.0, 'Paper': 9.0, 'E-waste': 60.0, 'Other': 5.0
}

# --- SEEDING FUNCTIONS ---

def clean_db():
    """Wipe data for a fresh start."""
    print("Cleaning database...")
    conn = sqlite3.connect(database.DB_PATH)
    try:
        conn.executescript("""
            DELETE FROM collections;
            DELETE FROM waste_records;
            DELETE FROM users;
            DELETE FROM drivers;
            DELETE FROM sectors;
            DELETE FROM audit_logs;
            DELETE FROM industry_requests;
            DELETE FROM allocations;
            DELETE FROM industries;
        """)
        conn.commit()
    finally:
        conn.close()

def seed_sectors():
    print(f"Seeding {len(SECTORS)} sectors...")
    for s in SECTORS:
        # Convert list format to simulate GeoJSON string
        poly_str = str({"type": "Polygon", "coordinates": [s['polygon']]}).replace("'", '"')
        database.create_sector(s['id'], s['name'], poly_str)

def seed_users_and_drivers():
    print("Seeding users and drivers...")
    
    drivers_list = []
    
    # 1. Create Drivers (4 per sector)
    driver_idx = 0
    for sector in SECTORS:
        for _ in range(4):
            if driver_idx < len(DRIVERS_NAMES):
                d_name = DRIVERS_NAMES[driver_idx]
                d_id = f"DRV_{100 + driver_idx}"
                
                # Active Status
                status = random.choice(['ONLINE', 'ONLINE', 'ON_ROUTE', 'OFFLINE'])
                
                database.create_driver(d_id, d_name, sector['id'])
                database.update_driver_status(d_id, status)
                drivers_list.append({"id": d_id, "sector": sector['id']})
                driver_idx += 1
    
    # 2. Create Households (20 per sector)
    for sector in SECTORS:
        base_lat = sector['polygon'][0][0]
        base_lon = sector['polygon'][0][1]
        
        for i in range(20):
            u_id = f"USR_{sector['id'].split('_')[1]}_{100 + i}"
            
            # Simple offset for location
            lat = base_lat + random.uniform(-0.005, 0.005)
            lon = base_lon + random.uniform(-0.005, 0.005)
            
            database.create_user(
                u_id, 
                f"Block {chr(65+i%5)}-{i+1}", 
                role='USER', 
                lat=lat, 
                lon=lon, 
                sector_id=sector['id']
            )

    return drivers_list

def seed_history(drivers):
    print("Seeding 7 days of collection history...")
    
    conn = sqlite3.connect(database.DB_PATH)
    conn.row_factory = sqlite3.Row
    
    # Get all users map
    users_rows = conn.execute("SELECT user_id, sector_id FROM users WHERE role='USER'").fetchall()
    users_by_sector = {}
    for r in users_rows:
        sid = r['sector_id']
        if sid not in users_by_sector: users_by_sector[sid] = []
        users_by_sector[sid].append(r['user_id'])
        
    start_date = datetime.now() - timedelta(days=7)
    
    collections_batch = []
    records_batch = []
    
    total_collections = 0
    
    # Iterate days
    for day in range(8): # 0 to 7 (today)
        curr_date = start_date + timedelta(days=day)
        is_today = (day == 7)
        date_str_base = curr_date.strftime('%Y-%m-%d')
        
        # Trend: increasing waste over the week for demo joy
        daily_volume_mult = 1.0 + (day * 0.1) 
        
        for sector in SECTORS:
            sector_users = users_by_sector.get(sector['id'], [])
            sector_drivers = [d for d in drivers if d['sector'] == sector['id']]
            
            if not sector_users or not sector_drivers: continue
            
            # 60% of users submit waste each day
            active_users = random.sample(sector_users, k=int(len(sector_users) * 0.6))
            
            for u_id in active_users:
                # Determine if collected
                status = 'COLLECTED'
                # leave some pending for today
                if is_today and random.random() > 0.7:
                    status = 'PENDING'
                
                w_type = random.choices(WASTE_TYPES, weights=[40, 30, 5, 5, 10, 2, 8])[0]
                weight = round(random.uniform(0.5, 4.0) * daily_volume_mult, 2)
                
                # Assign driver
                drv = random.choice(sector_drivers)
                
                # Times
                hour = random.randint(7, 19)
                mins = random.randint(0, 59)
                time_str = f"{date_str_base} {hour:02d}:{mins:02d}:00"
                
                if status == 'COLLECTED':
                    incentive = INCENTIVE_RATES[w_type] * weight
                    revenue = SELL_PRICES[w_type] * weight
                    
                    collections_batch.append((
                        u_id, drv['id'], sector['id'], w_type, 'COLLECTED', 
                        weight, incentive, revenue, 'OK', time_str, time_str
                    ))
                    
                    # Also add to waste_records for ML training data history
                    records_batch.append((
                        u_id, w_type, 0.95, weight, incentive, time_str
                    ))
                else:
                    # Pending
                    collections_batch.append((
                        u_id, drv['id'], sector['id'], None, 'PENDING', 
                        None, 0, 0, None, None, time_str
                    ))
                
                total_collections += 1

    # Bulk Insert
    print(f"Inserting {total_collections} records...")
    
    cur = conn.cursor()
    cur.executemany("""
        INSERT INTO collections (
            user_id, driver_id, sector_id, waste_type, status, 
            weight_kg, incentive_amount, revenue_amount, ai_validation, 
            collected_at, created_at
        ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    """, collections_batch)
    
    cur.executemany("""
        INSERT INTO waste_records (
            user_id, waste_type, confidence, weight_kg, 
            incentive_rupees, created_at
        ) VALUES (?, ?, ?, ?, ?, ?)
    """, records_batch)
    
    conn.commit()
    conn.close()
    print("✓ History seeded.")

def seed_admin_and_industry():
    print("Seeding Auth & Industry accounts...")
    
    # 1. Admin/CEO
    # Hash the password to match app.py logic
    demo_hash = hashlib.sha256("demo".encode()).hexdigest()
    
    database.create_user("CEO", "Headquarters", role="CEO", password_hash=demo_hash)
    database.create_user("ADMIN", "Admin Office", role="ADMIN", password_hash=demo_hash)
    database.create_user("OPS_MANAGER", "Central Hub", role="EMPLOYEE", password_hash=demo_hash)
    
    # 2. Industries
    industries = [
        ("IND_RECYCLE_01", "Plastic Recycling Plant"),
        ("IND_BIOGAS_01", "City Biogas Plant"),
        ("IND_METAL_01", "Steel Smelting Co")
    ]
    
    for i_id, i_type in industries:
        database.create_industry(i_id, i_type)
        # Create some random requests
        if random.random() > 0.3:
            database.add_industry_request(i_id, "Plastic", 500.0)

def main():
    clean_db()
    seed_sectors()
    drivers = seed_users_and_drivers()
    seed_history(drivers)
    seed_admin_and_industry()
    print("\nSUCCESS: Database seeded for DEMO.")

if __name__ == "__main__":
    main()
