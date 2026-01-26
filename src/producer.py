import os
import json
import time
import random
import math
from datetime import datetime

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
WEB_DIR = os.path.join(PROJECT_ROOT, "web")

RAW_ORDERS_PATH = os.path.join(WEB_DIR, "raw_orders.jsonl")

CENTER = {"lat": 18.5074, "lon": 73.8077}
RADIUS_KM = 100

ITEMS = ["Shoes", "Mobile", "Laptop", "Book", "Headphones", "Tshirt", "Charger", "Bottle"]


def random_point_within_radius(lat, lon, radius_km):
    radius_deg = radius_km / 111.0
    u = random.random()
    v = random.random()
    w = radius_deg * math.sqrt(u)
    t = 2 * math.pi * v
    dlat = w * math.cos(t)
    dlon = w * math.sin(t) / math.cos(math.radians(lat))
    return lat + dlat, lon + dlon


def main():
    os.makedirs(WEB_DIR, exist_ok=True)
    if not os.path.exists(RAW_ORDERS_PATH):
        open(RAW_ORDERS_PATH, "w", encoding="utf-8").close()

    print("✅ Producer started")
    print(f"📄 Writing RAW orders to: {RAW_ORDERS_PATH}")

    while True:
        cust_lat, cust_lon = random_point_within_radius(CENTER["lat"], CENTER["lon"], RADIUS_KM)

        weight = round(random.uniform(1, 35), 2)
        items = "|".join(random.sample(ITEMS, random.randint(1, 4)))

        order = {
            "order_id": f"ORD-{datetime.utcnow().strftime('%H%M%S')}-{random.randint(100,999)}",
            "customer_lat": cust_lat,
            "customer_lon": cust_lon,
            "weight_kg": weight,
            "items": items,
            "created_at": datetime.utcnow().isoformat()
        }

        with open(RAW_ORDERS_PATH, "a", encoding="utf-8") as f:
            f.write(json.dumps(order) + "\n")

        print("📦 RAW order:", order["order_id"])
        time.sleep(random.uniform(1.5, 4.0))


if __name__ == "__main__":
    main()
