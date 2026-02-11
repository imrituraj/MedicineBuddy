from flask import Flask, render_template, request, jsonify
from database import get_db_connection, normalize_api, init_db
import sqlite3
import random
import os

app = Flask(__name__)

# Ensure database is initialized on startup
init_db()

def calculate_savings(brand_price, generic_price):
    if brand_price <= 0: return 0
    return round(((brand_price - generic_price) / brand_price) * 100, 1)

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/suggest')
def suggest():
    query = request.args.get('q', '')
    if len(query) < 2:
        return jsonify([])
    
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM medicines WHERE name LIKE ? LIMIT 5", (f"%{query}%",))
    suggestions = [row['name'] for row in cursor.fetchall()]
    conn.close()
    return jsonify(suggestions)

@app.route('/search')
def search():
    query = request.args.get('query', '')
    if not query:
        return render_template('index.html', error="Please enter a medicine name.")
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # 1. Exact/Partial Match Search for Brand
    cursor.execute("SELECT * FROM medicines WHERE name LIKE ? LIMIT 1", (f"%{query}%",))
    brand_medicine = cursor.fetchone()
    
    if not brand_medicine:
        conn.close()
        return render_template('index.html', error=f"No branded medicine found for '{query}'. Try 'Lipitor' or 'Dolo'.")
    
    # 2. Find Generic Equivalents
    target_api = brand_medicine['api_concentration']
    
    cursor.execute('''
        SELECT * FROM medicines 
        WHERE api_concentration = ? 
        AND id != ? 
        ORDER BY price ASC
    ''', (target_api, brand_medicine['id']))
    
    generics = cursor.fetchall()
    conn.close()
    
    # 3. Prepare Data for View with Enhanced Metrics
    results = []
    for gen in generics:
        savings = calculate_savings(brand_medicine['price'], gen['price'])
        
        # Mock Data for Advanced UI
        reliability_score = random.randint(85, 99)
        price_history = [
            round(gen['price'] * random.uniform(0.9, 1.1), 2) for _ in range(6)
        ]
        
        results.append({
            "data": gen,
            "savings_pct": savings,
            "is_high_savings": savings > 50,
            "reliability_score": reliability_score,
            "price_history": price_history,
            "manufacturer_verified": random.choice([True, False])
        })
        
    return render_template('results.html', 
                           brand=brand_medicine, 
                           generics=results, 
                           query=query)

if __name__ == '__main__':
    debug_mode = os.environ.get('FLASK_DEBUG', '0') == '1'
    app.run(debug=debug_mode, host='0.0.0.0', port=int(os.environ.get('PORT', 5000)))
