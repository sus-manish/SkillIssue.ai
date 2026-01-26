import os
import json
import time
import random
import math
from datetime import datetime

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
WEB_DIR = os.path.join(PROJECT_ROOT, "web")

RAW_ORDERS_PATH = os.path.join(WEB_DIR, "raw_orders.jsonl")
CONFIG_PATH = os.path.join(WEB_DIR, "warehouse_config.json")

RADIUS_KM = 50
ITEMS = ["Shoes", "Mobile", "Laptop", "Book", "Headphones", "Tshirt", "Charger", "Bottle"]

def random_point_within_radius(lat, lon, radius_km):
    R = 6371
    distance = random.uniform(0, radius_km) / R
    bearing = random.uniform(0, 2 * math.pi)

    lat1 = math.radians(lat)
    lon1 = math.radians(lon)

    lat2 = math.asin(
        math.sin(lat1) * math.cos(distance) +
        math.cos(lat1) * math.sin(distance) * math.cos(bearing)
    )

    lon2 = lon1 + math.atan2(
        math.sin(bearing) * math.sin(distance) * math.cos(lat1),
        math.cos(distance) - math.sin(lat1) * math.sin(lat2)
    )

    return math.degrees(lat2), math.degrees(lon2)

def load_warehouses():
    if not os.path.exists(CONFIG_PATH):
        return [{"lat": 18.5074, "lon": 73.8077, "name": "Sarasbaug Warehouse"}]

    with open(CONFIG_PATH, "r") as f:
        data = json.load(f)

    return [
        {"lat": w["lat"], "lon": w["lon"], "name": w.get("name", "Warehouse")}
        for w in data.get("warehouses", {}).values() if w.get("active", True)
    ]

def main():
    os.makedirs(WEB_DIR, exist_ok=True)

    # 🧹 Clear old raw orders on restart
    open(RAW_ORDERS_PATH, "w").close()
    print("🧹 Cleared old raw orders")

    warehouses = load_warehouses()
    print(f"🏭 Warehouses loaded: {len(warehouses)}")
    print("✅ Producer started")

    while True:
        wh = random.choice(warehouses)
        cust_lat, cust_lon = random_point_within_radius(wh["lat"], wh["lon"], RADIUS_KM)

        order = {
            "order_id": f"ORD-{datetime.utcnow().strftime('%H%M%S')}-{random.randint(100,999)}",
            "customer_lat": cust_lat,
            "customer_lon": cust_lon,
            "weight_kg": round(random.uniform(1, 35), 2),
            "items": "|".join(random.sample(ITEMS, random.randint(1, 4))),
            "created_at": datetime.utcnow().isoformat()
        }

        with open(RAW_ORDERS_PATH, "a") as f:
            f.write(json.dumps(order) + "\n")

        print(f"📦 Order near {wh['name']}:", order["order_id"])
        time.sleep(30)

if __name__ == "__main__":
    main()