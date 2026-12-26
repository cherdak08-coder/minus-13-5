from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from pathlib import Path
import json

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "weight-data.json"

class Handler(SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=str(ROOT), **kwargs)

    def do_GET(self):
        if self.path == "/api/data":
            payload = DATA.read_text(encoding="utf-8") if DATA.exists() else "[]"
            body = payload.encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)
            return
        if self.path == "/":
            self.path = "/index.html"
        return super().do_GET()

    def do_POST(self):
        if self.path != "/api/data":
            self.send_error(404)
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length > 1_000_000:
                self.send_error(413)
                return
            data = json.loads(self.rfile.read(length).decode("utf-8"))
            if not isinstance(data, list):
                raise ValueError("Expected a list")
            DATA.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
            body = b'{"ok":true}'
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        except Exception:
            self.send_error(400, "Invalid data")

    def log_message(self, fmt, *args):
        print("%s - %s" % (self.address_string(), fmt % args))

if __name__ == "__main__":
    print("\\nМИНУС 13,5 запущен.")
    print("На компьютере: http://localhost:8765")
    print("На телефоне в той же Wi-Fi сети: http://IP-АДРЕС-КОМПЬЮТЕРА:8765")
    print("Оставь это окно открытым. Для остановки нажми Ctrl+C.\\n")
    ThreadingHTTPServer(("0.0.0.0", 8765), Handler).serve_forever()
