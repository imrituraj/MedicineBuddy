import random
import time

def fetch_current_price(medicine_name):
    """
    Simulates fetching the current market price from a pharmaceutical site.
    In a real scenario, this would use requests/BeautifulSoup to parse HTML.
    
    Returns:
        float: A mocked price (base price +/- variance)
        string: Source name
    """
    # Simulate network delay for realism
    time.sleep(0.5) 
    
    # Mock Logic:
    # 1. Scrape 'PlaceholderPharma.com'
    # 2. Extract price tag
    
    # Returning a random price for demo purposes
    # Base price calculation based on name length just to be deterministic-ish
    base_price = len(medicine_name) * 10 
    variance = random.uniform(-5.0, 5.0)
    final_price = round(abs(base_price + variance), 2)
    
    return {
        "price": final_price,
        "source": "PlaceholderPharma.com (Mock)",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
    }

if __name__ == "__main__":
    print(fetch_current_price("Paracetamol"))
