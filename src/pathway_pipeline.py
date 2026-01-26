import os
import json
import time
import math

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
WEB_DIR = os.path.join(PROJECT_ROOT, "web")

RAW_ORDERS_PATH = os.path.join(WEB_DIR, "raw_orders.jsonl")
OUTPUT_PATH = os.path.join(WEB_DIR, "output.jsonl")
CONFIG_PATH = os.path.join(WEB_DIR, "warehouse_config.json")

MAX_RADIUS_KM = 50
DELIVERED = {}

# 🧹 Clear old processed orders on restart
open(OUTPUT_PATH, "w").close()
print("🧹 Cleared old processed orders")

def pick_vehicle(weight):
    if weight <= 5: return "Bike"
    if weight <= 20: return "Van"
    return "Truck"

def haversine_km(lat1, lon1, lat2, lon2):
    R = 6371
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat/2)**2 + math.cos(p1)*math.cos(p2)*math.sin(dlon/2)**2
    return 2 * R * math.asin(math.sqrt(a))

def load_warehouses():
    if not os.path.exists(CONFIG_PATH):
        return [{"warehouse_id": "sarasbaug", "warehouse_name": "Sarasbaug Warehouse", "lat": 18.5074, "lon": 73.8077}]

    with open(CONFIG_PATH, "r") as f:
        data = json.load(f)

    return [
        {"warehouse_id": wid, "warehouse_name": w.get("name", wid), "lat": w["lat"], "lon": w["lon"]}
        for wid, w in data.get("warehouses", {}).items() if w.get("active", True)
    ]

print("🚀 Windows-compatible pipeline running...")

processed = set()

while True:
    warehouses = load_warehouses()

    if not os.path.exists(RAW_ORDERS_PATH):
        time.sleep(1)
        continue

    with open(RAW_ORDERS_PATH) as f:
        lines = f.readlines()

    new_orders = []

    for line in lines:
        try:
            order = json.loads(line)
        except:
            continue

        if order["order_id"] in processed:
            continue

        best_wh = min(warehouses, key=lambda w: haversine_km(order["customer_lat"], order["customer_lon"], w["lat"], w["lon"]))
        dist = haversine_km(order["customer_lat"], order["customer_lon"], best_wh["lat"], best_wh["lon"])

        if dist > MAX_RADIUS_KM:
            continue

        eta = max(5, int(dist * 3))

        order.update({
            "warehouse_id": best_wh["warehouse_id"],
            "warehouse_name": best_wh["warehouse_name"],
            "distance_km": dist,
            "vehicle": pick_vehicle(order["weight_kg"]),
            "eta_minutes": eta
        })

        DELIVERED[order["order_id"]] = time.time() + eta * 60
        new_orders.append(order)
        processed.add(order["order_id"])

    current_time = time.time()
    active_orders = []

    if os.path.exists(OUTPUT_PATH):
        with open(OUTPUT_PATH) as f:
            for line in f:
                try:
                    o = json.loads(line)
                    if DELIVERED.get(o["order_id"], current_time+1) > current_time:
                        active_orders.append(o)
                except:
                    continue

    active_orders.extend(new_orders)

    with open(OUTPUT_PATH, "w") as f:
        for o in active_orders:
            f.write(json.dumps(o) + "\n")

    if new_orders:
        print(f"✅ Processed {len(new_orders)} orders")

    time.sleep(1)