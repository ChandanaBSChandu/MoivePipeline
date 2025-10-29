# debug_db.py
import sqlalchemy
import os

print("Testing database connection...")

try:
    
    engine = sqlalchemy.create_engine('sqlite:///movies.db')
    with engine.begin() as conn:
        conn.execute(sqlalchemy.text("""
            CREATE TABLE IF NOT EXISTS test_table (
                id INTEGER PRIMARY KEY,
                name TEXT
            )
        """))
        conn.execute(sqlalchemy.text("INSERT INTO test_table (name) VALUES ('test')"))
    
    print(" Database connection successful!")
    if os.path.exists('movies.db'):
        size = os.path.getsize('movies.db')
        print(f" Database file exists: movies.db ({size} bytes)")
    else:
        print(" Database file not created")
        
except Exception as e:
    print(f" Database error: {e}")
    import traceback
    traceback.print_exc()