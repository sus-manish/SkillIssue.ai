# src/pathway_pipeline.py  (Pathway 0.29.0 stable)
import os
import json
import math
import pathway as pw

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
WEB_DIR = os.path.join(PROJECT_ROOT, "web")

RAW_ORDERS_PATH = os.path.join(WEB_DIR, "raw_orders.jsonl")
CONFIG_PATH = os.path.join(WEB_DIR, "warehouse_config.json")
WAREHOUSE_SNAPSHOT_PATH = os.path.join(WEB_DIR, "warehouses_snapshot.jsonl")
OUTPUT_PATH = os.path.join(WEB_DIR, "output.jsonl")


def haversine_km(lat1, lon1, lat2, lon2):
    R = 6371.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dlat = math.radians(lat2 - lat1)
    dlon = math.radians(lon2 - lon1)
    a = math.sin(dlat / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dlon / 2) ** 2
    return 2 * R * math.asin(math.sqrt(a))


def pick_vehicle(weight_kg: float) -> str:
    if weight_kg <= 5:
        return "Bike"
    if weight_kg <= 20:
        return "Van"
    return "Truck"


def ensure_files():
    os.makedirs(WEB_DIR, exist_ok=True)

    # Create default config if missing
    if not os.path.exists(CONFIG_PATH):
        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(
                {
                    "warehouses": {
                        "sarasbaug": {
                            "name": "Sarasbaug Warehouse",
                            "lat": 18.5074,
                            "lon": 73.8077,
                            "active": True,
                            "radius_km": 100,
                            "fleet": {"bikes": 2, "vans": 2, "trucks": 1},
                        }
                    }
                },
                f,
                indent=2,
            )

    if not os.path.exists(RAW_ORDERS_PATH):
        open(RAW_ORDERS_PATH, "w", encoding="utf-8").close()

    if not os.path.exists(OUTPUT_PATH):
        open(OUTPUT_PATH, "w", encoding="utf-8").close()


def build_warehouse_snapshot():
    """
    Reads warehouse_config.json and writes a clean jsonl file:
    web/warehouses_snapshot.jsonl
    """
    try:
        with open(CONFIG_PATH, "r", encoding="utf-8") as f:
            cfg = json.load(f)
    except Exception:
        cfg = {"warehouses": {}}

    warehouses = cfg.get("warehouses") or {}

    rows = []
    for wid, w in warehouses.items():
        rows.append(
            {
                "warehouse_id": str(wid),
                "warehouse_name": str(w.get("name", wid)),
                "lat": float(w.get("lat")),
                "lon": float(w.get("lon")),
                "active": bool(w.get("active", True)),
                "radius_km": float(w.get("radius_km", 50)),
            }
        )

    # If config is empty, force a default warehouse so pipeline doesn't crash
    if len(rows) == 0:
        rows.append(
            {
                "warehouse_id": "sarasbaug",
                "warehouse_name": "Sarasbaug Warehouse",
                "lat": 18.5074,
                "lon": 73.8077,
                "active": True,
                "radius_km": 100.0,
            }
        )

    with open(WAREHOUSE_SNAPSHOT_PATH, "w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r) + "\n")

    print(f"🏭 Warehouses snapshot written: {WAREHOUSE_SNAPSHOT_PATH} ({len(rows)} rows)")


def main():
    ensure_files()
    build_warehouse_snapshot()

    print("✅ Pathway pipeline started (v0.29.0)")
    print("📥 RAW orders:", RAW_ORDERS_PATH)
    print("📥 Config    :", CONFIG_PATH)
    print("📥 Snapshot  :", WAREHOUSE_SNAPSHOT_PATH)
    print("📤 Output    :", OUTPUT_PATH)

    # 1) Stream RAW orders
    raw_orders = pw.io.jsonlines.read(
        RAW_ORDERS_PATH,
        schema=pw.schema_from_types(
            order_id=str,
            customer_lat=float,
            customer_lon=float,
            weight_kg=float,
            items=str,
            created_at=str,
        ),
        mode="streaming",
    )

    # 2) Read warehouses snapshot (static file)
    warehouses = pw.io.jsonlines.read(
        WAREHOUSE_SNAPSHOT_PATH,
        schema=pw.schema_from_types(
            warehouse_id=str,
            warehouse_name=str,
            lat=float,
            lon=float,
            active=bool,
            radius_km=float,
        ),
        mode="static",
    )

    # 3) Cross join orders x warehouses
    joined = raw_orders.join(warehouses, how="cross")

    scored = joined.select(
        order_id=pw.this.order_id,
        customer_lat=pw.this.customer_lat,
        customer_lon=pw.this.customer_lon,
        weight_kg=pw.this.weight_kg,
        items=pw.this.items,
        created_at=pw.this.created_at,

        warehouse_id=pw.this.warehouse_id,
        warehouse_name=pw.this.warehouse_name,
        active=pw.this.active,
        radius_km=pw.this.radius_km,

        distance_km=pw.apply(
            haversine_km,
            pw.this.customer_lat,
            pw.this.customer_lon,
            pw.this.lat,
            pw.this.lon,
        ),
    )

    # 4) Filter active + within radius
    valid = scored.filter(pw.this.active & (pw.this.distance_km <= pw.this.radius_km))

    # 5) Nearest warehouse per order
    best = valid.groupby(pw.this.order_id).reduce(
        pw.this.order_id,
        customer_lat=pw.reducers.any(pw.this.customer_lat),
        customer_lon=pw.reducers.any(pw.this.customer_lon),
        weight_kg=pw.reducers.any(pw.this.weight_kg),
        items=pw.reducers.any(pw.this.items),
        created_at=pw.reducers.any(pw.this.created_at),

        warehouse_id=pw.reducers.argmin(pw.this.distance_km, pw.this.warehouse_id),
        warehouse_name=pw.reducers.argmin(pw.this.distance_km, pw.this.warehouse_name),
        distance_km=pw.reducers.min(pw.this.distance_km),
    )

    processed = best.select(
        order_id=pw.this.order_id,
        warehouse_id=pw.this.warehouse_id,
        warehouse_name=pw.this.warehouse_name,
        customer_lat=pw.this.customer_lat,
        customer_lon=pw.this.customer_lon,
        distance_km=pw.this.distance_km,
        weight_kg=pw.this.weight_kg,
        items=pw.this.items,
        vehicle=pw.apply(pick_vehicle, pw.this.weight_kg),
        eta_minutes=pw.apply(lambda d: max(5, int(d * 3.0)), pw.this.distance_km),
    )

    pw.io.jsonlines.write(processed, OUTPUT_PATH)
    pw.run()


if __name__ == "__main__":
    main()
