import sqlite3
# import pandas as pd # Removing pandas dependency
from faker import Faker
import random
import re

# Initialize Faker
fake = Faker()

DB_NAME = "medicines.db"
NORMALIZATION_MAP = {
    "acetaminophen": "paracetamol",
    "tylenol": "paracetamol",
    "advil": "ibuprofen",
    "motrin": "ibuprofen",
}

class MedicineDataIngestor:
    def __init__(self, db_name=DB_NAME):
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()

    def normalize_api(self, api_string):
        """
        Normalize API names to handle aliases and formatting.
        """
        if not api_string:
            return ""
        
        # Basic cleaning
        normalized = re.sub(r'\s+', ' ', api_string.strip().lower())
        
        # Alias mapping
        for alias, standard in NORMALIZATION_MAP.items():
            if alias in normalized:
                normalized = normalized.replace(alias, standard)
                
        return normalized

    def generate_fake_data(self, count=1000):
        print(f"Generating {count} synthetic records...")
        
        common_apis = [
            ("Paracetamol", ["500mg", "650mg"]),
            ("Ibuprofen", ["200mg", "400mg"]),
            ("Atorvastatin", ["10mg", "20mg", "40mg"]),
            ("Metformin", ["500mg", "850mg", "1000mg"]),
            ("Amoxicillin", ["250mg", "500mg"]),
            ("Omeprazole", ["20mg", "40mg"]),
            ("Amlodipine", ["5mg", "10mg"]),
        ]
        
        data = []
        for _ in range(count):
            api_name, strengths = random.choice(common_apis)
            strength = random.choice(strengths)
            is_generic = random.choice([True, False])
            
            # Generate Name
            if is_generic:
                brand_name = f"Generic {api_name} {strength}"
                manufacturer = fake.company() + " Generics"
                price_base = random.uniform(5, 50)
            else:
                brand_name = fake.word().capitalize() + " " + strength
                manufacturer = fake.company() + " Pharma"
                # Brands are expensive
                price_base = random.uniform(50, 200)

            record = {
                "name": brand_name,
                "generic_name": api_name,
                "api_concentration": self.normalize_api(f"{api_name} {strength}"),
                "manufacturer": manufacturer,
                "price": round(price_base, 2),
                "is_generic": is_generic
            }
            data.append(record)
            
        return data

    def upsert_data(self, data_list):
        print(f"Upserting {len(data_list)} records into database...")
        
        for row in data_list:
            # Check for existing
            self.cursor.execute('''
                SELECT id FROM medicines WHERE name = ? AND manufacturer = ?
            ''', (row['name'], row['manufacturer']))
            
            existing = self.cursor.fetchone()
            
            if existing:
                # Update
                self.cursor.execute('''
                    UPDATE medicines 
                    SET price = ?, api_concentration = ?
                    WHERE id = ?
                ''', (row['price'], row['api_concentration'], existing[0]))
            else:
                # Insert
                self.cursor.execute('''
                    INSERT INTO medicines (name, generic_name, api_concentration, manufacturer, price, is_generic)
                    VALUES (?, ?, ?, ?, ?, ?)
                ''', (row['name'], row['generic_name'], row['api_concentration'], 
                      row['manufacturer'], row['price'], row['is_generic']))
        
        self.conn.commit()
        print("Upsert complete.")

    def close(self):
        self.conn.close()

if __name__ == "__main__":
    ingestor = MedicineDataIngestor()
    
    # Generate Dummy Data
    data = ingestor.generate_fake_data(1000)
    
    # Ingest
    ingestor.upsert_data(data)
    
    ingestor.close()
