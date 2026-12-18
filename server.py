from http.server import BaseHTTPRequestHandler, HTTPServer
import json
from urllib.parse import urlparse, parse_qs
from app import get_quote

HTML_PAGE = """<!doctype html>
<html>
<head>
  <meta charset="utf-8"/>
  <title>MultiHopper Route & Revenue-Share</title>
  <style>
    body { font-family: system-ui, sans-serif; max-width: 680px; margin: 40px auto; padding: 0 16px; background: #0b0f17; color: #e6edf3; }
    .card { background: #161b22; border: 1px solid #30363d; border-radius: 10px; padding: 20px; }
    input, select, button { padding: 8px 12px; margin: 6px 4px; border-radius: 6px; border: 1px solid #30363d; background: #0d1117; color: #e6edf3; }
    button { background: #238636; border: none; cursor: pointer; font-weight: 600; }
    pre { background: #0d1117; padding: 12px; border-radius: 6px; overflow-x: auto; }
  </style>
</head>
<body>
  <h2>MultiHopper Solana Route &amp; Fee-Share</h2>
  <div class="card">
    <label>From:</label>
    <select id="from"><option>SOL</option><option>USDC</option></select>
    <label>To:</label>
    <select id="to"><option>USDC</option><option>SOL</option><option>USDT</option></select>
    <label>Amount:</label>
    <input id="amt" type="number" step="0.1" value="1.0"/>
    <button onclick="fetchQuote()">Get Route Quote</button>
    <pre id="out">Click "Get Route Quote" to fetch live Solana routing...</pre>
  </div>
  <script>
    async function fetchQuote() {
      const f = document.getElementById('from').value;
      const t = document.getElementById('to').value;
      const a = document.getElementById('amt').value;
      document.getElementById('out').textContent = 'Loading...';
      const r = await fetch(`/api/quote?from=${f}&to=${t}&amount=${a}`);
      const d = await r.json();
      document.getElementById('out').textContent = JSON.stringify(d, null, 2);
    }
  </script>
</body>
</html>"""

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        parsed = urlparse(self.path)
        if parsed.path == "/api/quote":
            qs = parse_qs(parsed.query)
            f = qs.get("from", ["SOL"])[0]
            t = qs.get("to", ["USDC"])[0]
            a = float(qs.get("amount", ["1.0"])[0])
            try:
                res = get_quote(f, t, a)
                body = json.dumps(res).encode("utf-8")
                self.send_response(200)
            except Exception as e:
                body = json.dumps({"error": str(e)}).encode("utf-8")
                self.send_response(500)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_response(200)
            self.send_header("Content-Type", "text/html")
            self.end_headers()
            self.wfile.write(HTML_PAGE.encode("utf-8"))

if __name__ == "__main__":
    print("Serving MultiHopper dashboard on http://127.0.0.1:8787")
    HTTPServer(("127.0.0.1", 8787), Handler).serve_forever()
