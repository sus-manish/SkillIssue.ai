from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
import os
import json

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
WEB_DIR = os.path.join(PROJECT_ROOT, "web")

CONFIG_PATH = os.path.join(WEB_DIR, "warehouse_config.json")
ORDERS_PATH = os.path.join(WEB_DIR, "output.jsonl")


class Handler(SimpleHTTPRequestHandler):
    def translate_path(self, path: str) -> str:
        path = path.split("?", 1)[0]
        path = path.split("#", 1)[0]

        if path == "/":
            path = "/map.html"

        rel = path.lstrip("/")
        return os.path.join(WEB_DIR, rel)

    def _set_cors_headers(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Methods", "GET, POST, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")

    def _send_json(self, obj, status=200):
        data = json.dumps(obj, indent=2).encode("utf-8")
        self.send_response(status)
        self._set_cors_headers()
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_OPTIONS(self):
        self.send_response(200)
        self._set_cors_headers()
        self.end_headers()

    def do_GET(self):
        if self.path.startswith("/api/warehouse_config"):
            if not os.path.exists(CONFIG_PATH):
                default = {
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
                }
                self._send_json(default)
                return

            with open(CONFIG_PATH, "r", encoding="utf-8") as f:
                self._send_json(json.load(f))
            return

        if self.path.startswith("/api/orders"):
            if not os.path.exists(ORDERS_PATH):
                self.send_response(200)
                self._set_cors_headers()
                self.send_header("Content-Type", "text/plain; charset=utf-8")
                self.end_headers()
                self.wfile.write(b"")
                return

            with open(ORDERS_PATH, "r", encoding="utf-8") as f:
                data = f.read()

            encoded = data.encode("utf-8")
            self.send_response(200)
            self._set_cors_headers()
            self.send_header("Content-Type", "text/plain; charset=utf-8")
            self.send_header("Cache-Control", "no-cache")
            self.send_header("Content-Length", str(len(encoded)))
            self.end_headers()
            self.wfile.write(encoded)
            return

        return super().do_GET()

    def do_POST(self):
        if self.path.startswith("/api/save_warehouse_config"):
            length = int(self.headers.get("Content-Length", 0))
            raw = self.rfile.read(length).decode("utf-8")

            try:
                data = json.loads(raw)
            except Exception:
                self._send_json({"ok": False, "error": "Invalid JSON"}, status=400)
                return

            os.makedirs(WEB_DIR, exist_ok=True)
            with open(CONFIG_PATH, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)

            self._send_json({"ok": True})
            return

        self._send_json({"ok": False, "error": "Unknown endpoint"}, status=404)


def main():
    os.makedirs(WEB_DIR, exist_ok=True)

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

    if not os.path.exists(ORDERS_PATH):
        open(ORDERS_PATH, "w", encoding="utf-8").close()

    host = "127.0.0.1"
    port = 8000

    print(f"✅ Serving web folder: {WEB_DIR}")
    print(f"🌍 Map   : http://{host}:{port}/map.html")
    print(f"🛠️ Admin : http://{host}:{port}/admin.html")

    httpd = ThreadingHTTPServer((host, port), Handler)
    httpd.serve_forever()


if __name__ == "__main__":
    main()
