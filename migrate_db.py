"""
migrate_db.py
Standalone script to migrate existing database
Run this if you get "no such column" errors
"""

import sqlite3
from pathlib import Path

DB_PATH = Path("waste_system.db")

if not DB_PATH.exists():
    print("Database doesn't exist. Run seed_data.py first.")
    exit(1)

print("=" * 60)
print("Database Migration Script")
print("=" * 60)

conn = sqlite3.connect(DB_PATH)
conn.row_factory = sqlite3.Row

try:
    # Check collections table
    try:
        cursor = conn.execute("PRAGMA table_info(collections)")
        columns = [row[1] for row in cursor.fetchall()]
        print(f"Current collections columns: {columns}")
        
        if 'sector_id' not in columns:
            print("\nMigrating collections table...")
            conn.execute("ALTER TABLE collections ADD COLUMN sector_id TEXT")
            print("✓ Added sector_id")
        
        if 'waste_type' not in columns:
            conn.execute("ALTER TABLE collections ADD COLUMN waste_type TEXT")
            print("✓ Added waste_type")
        
        if 'incentive_amount' not in columns:
            conn.execute("ALTER TABLE collections ADD COLUMN incentive_amount REAL DEFAULT 0")
            print("✓ Added incentive_amount")
        
        if 'revenue_amount' not in columns:
            conn.execute("ALTER TABLE collections ADD COLUMN revenue_amount REAL DEFAULT 0")
            print("✓ Added revenue_amount")
    except Exception as e:
        print(f"Error checking collections: {e}")
    
    # Check users table
    try:
        cursor = conn.execute("PRAGMA table_info(users)")
        user_columns = [row[1] for row in cursor.fetchall()]
        print(f"\nCurrent users columns: {user_columns}")
        
        new_columns = {
            'lat': 'REAL',
            'lon': 'REAL',
            'sector_id': 'TEXT',
            'role': "TEXT DEFAULT 'USER'",
            'password_hash': 'TEXT',
            'profile_photo': 'TEXT',
            'taluk': 'TEXT'
        }
        
        for col_name, col_type in new_columns.items():
            if col_name not in user_columns:
                conn.execute(f"ALTER TABLE users ADD COLUMN {col_name} {col_type}")
                print(f"✓ Added {col_name} to users")
    except Exception as e:
        print(f"Error checking users: {e}")
    
    # Create indexes
    try:
        conn.execute("CREATE INDEX IF NOT EXISTS idx_collections_sector ON collections(sector_id)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_collections_driver ON collections(driver_id)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_collections_collected_at ON collections(collected_at)")
        conn.execute("CREATE INDEX IF NOT EXISTS idx_collections_waste_type ON collections(waste_type)")
        print("\n✓ Created indexes")
    except Exception as e:
        print(f"Index creation note: {e}")
    
    conn.commit()
    print("\n" + "=" * 60)
    print("✓ Migration complete!")
    print("=" * 60)
    print("\nYou can now run: python app.py")
    
except Exception as e:
    print(f"\n✗ Migration error: {e}")
    conn.rollback()
finally:
    conn.close()
