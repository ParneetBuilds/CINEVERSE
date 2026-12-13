# CINEVERSE demo payment relay. No real money. Run: python server.py
import glob, json, os, socket, sys, threading, time, webbrowser, http.server as H
PORT = 8000
HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = max(glob.glob(os.path.join(HERE, "CINEVERSE*.html")), key=os.path.getmtime)
S = {}
def ip():
    if len(sys.argv) > 1: return sys.argv[1]  # optional: python server.py 192.168.1.5
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("10.255.255.255", 1)); return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"
    finally:
        s.close()
def step(ref, action, data):
    v = S.get(ref)
    if action == "create" and not v:
        v = S[ref] = {"movie": str(data.get("movie"))[:120], "amt": data.get("amt"), "state": "waiting", "end": time.time() + 300}
    if not v:
        return {"state": "missing"}
    if v["state"] in ("waiting", "initiated"):
        if time.time() > v["end"]: v["state"] = "expired"
        elif action in ("initiated", "confirmed", "cancelled"): v["state"] = action
    return dict(v, left=max(0, int(v["end"] - time.time())))
class R(H.BaseHTTPRequestHandler):
    def send(self, body, kind="application/json"):
        self.send_response(200); self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Cache-Control", "no-store"); self.send_header("Access-Control-Allow-Origin", "null"); self.end_headers(); self.wfile.write(body)
    def do_GET(self):
        p = self.path.split("?")[0]
        if p == "/":
            with open(PAGE, "rb") as f: self.send(f.read(), "text/html")
        elif p == "/api/host": self.send(json.dumps({"base": f"http://{ip()}:{PORT}/"}).encode())
        else: self.send_error(404)
    def do_POST(self):
        d = json.loads(self.rfile.read(min(int(self.headers.get("Content-Length", 0)), 2000)) or b"{}")
        self.send(json.dumps(step(self.path.rsplit("/", 1)[-1], d.get("action"), d)).encode())
    def log_message(self, *a): pass
server = H.ThreadingHTTPServer(("0.0.0.0", PORT), R)
url = f"http://{ip()}:{PORT}/"
print("CINEVERSE demo is running at", url, "- keep this window open.")
threading.Timer(1, webbrowser.open, [url]).start()
server.serve_forever()
