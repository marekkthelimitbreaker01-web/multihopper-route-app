from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from urllib.parse import urlparse, parse_qs
from app import get_quote, estimate_monthly_revenue

HTML_PAGE = """<!doctype html>
<html>
<head>
  <meta charset="utf-8"/>
  <title>MultiHopper Route & Revenue-Share</title>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 720px; margin: 40px auto; padding: 0 16px; background: #0b0f17; color: #e6edf3; }
    .card { background: #161b22; border: 1px solid #30363d; border-radius: 10px; padding: 20px; margin-bottom: 18px; }
    h2, h3 { margin-top: 0; }
    input, select, button { padding: 8px 12px; margin: 6px 4px; border-radius: 6px; border: 1px solid #30363d; background: #0d1117; color: #e6edf3; }
    button { background: #238636; border: none; cursor: pointer; font-weight: 600; }
    button:hover { background: #2ea043; }
    pre { background: #0d1117; padding: 12px; border-radius: 6px; overflow-x: auto; }
  </style>
</head>
<body>
  <h2>MultiHopper Solana Route &amp; Fee-Share</h2>
  <div class="card">
    <h3>Live Route Quote</h3>
    <label>From:</label>
    <select id="from"><option>SOL</option><option>USDC</option><option>USDT</option></select>
    <label>To:</label>
    <select id="to"><option>USDC</option><option>SOL</option><option>USDT</option></select>
    <label>Amount:</label>
    <input id="amt" type="number" step="0.1" min="0.0001" value="1.0"/>
    <button onclick="fetchQuote()">Get Route Quote</button>
    <pre id="out">Click "Get Route Quote" to fetch live Solana routing...</pre>
  </div>
  <div class="card">
    <h3>Integrator Revenue-Share Simulator (0.25% of volume)</h3>
    <label>Daily Volume (USD):</label>
    <input id="vol" type="number" step="100" min="0" value="10000"/>
    <label>Total Fee (bps):</label>
    <input id="bps" type="number" step="5" min="0" value="50"/>
    <button onclick="calcRev()">Estimate Revenue</button>
    <pre id="rev">Enter daily volume to project daily, monthly, and yearly integrator fees...</pre>
  </div>
  <script>
    async function fetchQuote() {
      const f = document.getElementById('from').value;
      const t = document.getElementById('to').value;
      const a = document.getElementById('amt').value;
      document.getElementById('out').textContent = 'Loading...';
      const r = await fetch(`/api/quote?from=${encodeURIComponent(f)}&to=${encodeURIComponent(t)}&amount=${encodeURIComponent(a)}`);
      const d = await r.json();
      document.getElementById('out').textContent = JSON.stringify(d, null, 2);
    }
    async function calcRev() {
      const v = document.getElementById('vol').value;
      const b = document.getElementById('bps').value;
      const r = await fetch(`/api/revenue?daily_volume=${encodeURIComponent(v)}&fee_bps=${encodeURIComponent(b)}`);
      const d = await r.json();
      document.getElementById('rev').textContent = JSON.stringify(d, null, 2);
    }
  </script>
</body>
</html>"""


class Handler(BaseHTTPRequestHandler):
    def _send_json(self, code: int, payload: dict):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        parsed = urlparse(self.path)
        qs = parse_qs(parsed.query)

        if parsed.path == "/api/health":
            self._send_json(200, {"ok": True, "service": "multihopper-route-app"})
        elif parsed.path == "/api/quote":
            f = qs.get("from", ["SOL"])[0]
            t = qs.get("to", ["USDC"])[0]
            try:
                a = float(qs.get("amount", ["1.0"])[0])
                fee_bps = int(qs.get("fee_bps", ["50"])[0])
                res = get_quote(f, t, a, fee_bps=fee_bps)
                self._send_json(200, res)
            except ValueError as e:
                self._send_json(400, {"error": str(e)})
            except Exception as e:
                self._send_json(500, {"error": str(e)})
        elif parsed.path == "/api/revenue":
            try:
                daily_vol = float(qs.get("daily_volume", ["10000"])[0])
                fee_bps = int(qs.get("fee_bps", ["50"])[0])
                res = estimate_monthly_revenue(daily_vol, fee_bps=fee_bps)
                self._send_json(200, res)
            except ValueError as e:
                self._send_json(400, {"error": str(e)})
        else:
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(HTML_PAGE.encode("utf-8"))


if __name__ == "__main__":
    print("Serving MultiHopper dashboard on http://127.0.0.1:8787")
    HTTPServer(("127.0.0.1", 8787), Handler).serve_forever()
