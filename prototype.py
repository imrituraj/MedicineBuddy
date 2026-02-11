import sqlite3
from rapidfuzz import process, fuzz

# --- Part 1: Database Setup (Schema) ---
def setup_database():
    conn = sqlite3.connect(':memory:') # Using in-memory DB for demo
    cursor = conn.cursor()
    
    # Create Tables
    cursor.executescript('''
        CREATE TABLE ingredients (
            id INTEGER PRIMARY KEY,
            name TEXT UNIQUE,
            description TEXT
        );

        CREATE TABLE brands (
            id INTEGER PRIMARY KEY,
            name TEXT,
            is_generic BOOLEAN DEFAULT 0
        );

        CREATE TABLE brand_ingredients (
            brand_id INTEGER,
            ingredient_id INTEGER,
            strength TEXT,
            PRIMARY KEY (brand_id, ingredient_id),
            FOREIGN KEY (brand_id) REFERENCES brands(id),
            FOREIGN KEY (ingredient_id) REFERENCES ingredients(id)
        );
    ''')
    
    # Mock Data
    cursor.execute("INSERT INTO ingredients (name) VALUES ('Paracetamol')")
    cursor.execute("INSERT INTO ingredients (name) VALUES ('Ibuprofen')")
    
    cursor.execute("INSERT INTO brands (name, is_generic) VALUES ('Crocin 650', 0)")
    cursor.execute("INSERT INTO brands (name, is_generic) VALUES ('Dolo 650', 0)")
    cursor.execute("INSERT INTO brands (name, is_generic) VALUES ('Generic Paracetamol', 1)")
    
    conn.commit()
    print("Database setup complete with mock data.")
    return conn

# --- Part 2: Fuzzy Matching Logic ---
class MedicineSuggestor:
    def __init__(self, db_conn):
        self.conn = db_conn
        self.cache = self._load_brands()
        
    def _load_brands(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT name FROM brands")
        return [row[0] for row in cursor.fetchall()]

    def search(self, user_input):
        print(f"\nSearching for: '{user_input}'")
        # Extract top 3 matches
        results = process.extract(
            user_input, 
            self.cache, 
            scorer=fuzz.WRatio, 
            limit=3,
            score_cutoff=50
        )
        
        if not results:
            print("No matches found.")
            return

        print("Did you mean?")
        for match_name, score, _ in results:
            print(f"- {match_name} (Confidence: {score:.1f}%)")

# --- Execution ---
if __name__ == "__main__":
    # Initialize
    db = setup_database()
    app = MedicineSuggestor(db)
    
    # Test Cases
    app.search("Crocine")       # Typo
    app.search("Dolo")          # Partial
    app.search("Paracitamol")   # Ingredient Typo (Note: Needs ingredient search logic to match this, this demo matches brands)
