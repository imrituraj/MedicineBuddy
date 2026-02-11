import sqlite3
import re
import os

# Use Railway Volume path if available, otherwise use the script's directory
_DB_DIR = os.environ.get("DATABASE_DIR", os.path.dirname(os.path.abspath(__file__)))
DB_NAME = os.path.join(_DB_DIR, "medicines.db")

def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

def normalize_api(api_string):
    """
    Standardizes API strings to ensure better matching.
    Example: "Paracetamol 500mg" -> "paracetamol 500mg"
    - Lowercase
    - Remove extra spaces
    """
    if not api_string:
        return ""
    return re.sub(r'\s+', ' ', api_string.strip().lower())

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Create Medicines Table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS medicines (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            generic_name TEXT,
            api_concentration TEXT, -- Normalized API string
            manufacturer TEXT,
            price REAL,
            is_generic BOOLEAN DEFAULT 0
        )
    ''')
    
    # Seed Data for Demo
    medicines = [
        # Brand
        ("Lipitor", "Atorvastatin", "atorvastatin 10mg", "Pfizer", 200.0, 0),
        ("Crocin 650", "Paracetamol", "paracetamol 650mg", "GSK", 30.0, 0),
        ("Dolo 650", "Paracetamol", "paracetamol 650mg", "Micro Labs", 32.0, 0),
        ("Augmentin 625", "Amoxicillin + Clavulanic Acid", "amoxicillin 500mg + clavulanic acid 125mg", "GSK", 250.0, 0),
        
        # Generics / Cheaper Alternatives
        ("Atorva 10", "Atorvastatin", "atorvastatin 10mg", "Zydus", 15.0, 1),
        ("Paracip 650", "Paracetamol", "paracetamol 650mg", "Cipla", 8.0, 1),
        ("P-650", "Paracetamol", "paracetamol 650mg", "Apex", 7.5, 1),
        ("Moxikind-CV 625", "Amoxicillin + Clavulanic Acid", "amoxicillin 500mg + clavulanic acid 125mg", "Mankind", 120.0, 1)
    ]
    
    cursor.execute("SELECT count(*) FROM medicines")
    if cursor.fetchone()[0] == 0:
        cursor.executemany('''
            INSERT INTO medicines (name, generic_name, api_concentration, manufacturer, price, is_generic)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', medicines)
        print("Database seeded with initial data.")
    
    conn.commit()
    conn.close()

def find_alternatives(brand_name):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 1. Find the target drug
    # using LIKE for partial matching for now (Fuzzy search in app logic)
    cursor.execute("SELECT * FROM medicines WHERE name LIKE ? LIMIT 1", (f"%{brand_name}%",))
    target = cursor.fetchone()
    
    if not target:
        conn.close()
        return None, []
    
    # 2. Find Generics with same API
    cursor.execute('''
        SELECT * FROM medicines 
        WHERE api_concentration = ? 
        AND id != ? 
        ORDER BY price ASC
    ''', (target['api_concentration'], target['id']))
    
    alternatives = cursor.fetchall()
    conn.close()
    
    return target, alternatives

if __name__ == "__main__":
    init_db()
