import sqlite3
import os
db_path = r'c:/Users/fahmida/Desktop/Final Flask Web App/instance/app.db'
instance_path = r'c:/Users/fahmida/Desktop/Final Flask Web App/instance'

print(f"DB path exists: {os.path.exists(db_path)}")
print(f"Instance dir exists: {os.path.exists(instance_path)}")
print(f"DB path writable dir: {os.access(os.path.dirname(db_path) if os.path.dirname(db_path) else '.', os.W_OK)}")
print(f"DB file size: {os.path.getsize(db_path) if os.path.exists(db_path) else 'N/A'}")

if os.path.exists(db_path):
    try:
        conn = sqlite3.connect(db_path)
        c = conn.cursor()
        c.execute("SELECT name FROM sqlite_master WHERE type='table';")
        tables = c.fetchall()
        print(f"Tables: {tables}")
        
        if ('characters',) in tables:
            c.execute("SELECT COUNT(*) FROM characters;")
            count = c.fetchone()[0]
            print(f"Characters count: {count}")
            
            c.execute("SELECT * FROM characters LIMIT 3;")
            rows = c.fetchall()
            print("Sample rows:")
            for row in rows:
                print(row)
        else:
            print("No characters table")
        conn.close()
    except Exception as e:
        print(f"DB query error: {e}")
else:
    print("DB file missing - will be created on first app run")

