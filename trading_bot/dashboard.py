import json
import re
import os
from flask import Flask, render_template_string

app = Flask(__name__)

LOG_FILE = os.path.join(os.path.dirname(__file__), "trading_bot.log")

HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0"/>
  <title>Trading Bot Dashboard</title>
  <style>
    * { box-sizing: border-box; margin: 0; padding: 0; }
    body { font-family: 'Segoe UI', sans-serif; background: #0f172a; color: #e2e8f0; min-height: 100vh; }

    header {
      background: linear-gradient(135deg, #1e293b, #0f172a);
      padding: 24px 40px;
      border-bottom: 1px solid #334155;
      display: flex; align-items: center; gap: 16px;
    }
    header h1 { font-size: 1.6rem; color: #f8fafc; }
    header span { font-size: 0.85rem; color: #94a3b8; }

    .stats {
      display: flex; gap: 20px; padding: 28px 40px; flex-wrap: wrap;
    }
    .card {
      background: #1e293b; border: 1px solid #334155; border-radius: 12px;
      padding: 20px 28px; min-width: 160px; flex: 1;
    }
    .card .label { font-size: 0.75rem; color: #94a3b8; text-transform: uppercase; letter-spacing: 1px; }
    .card .value { font-size: 2rem; font-weight: 700; margin-top: 6px; }
    .card.total .value  { color: #60a5fa; }
    .card.filled .value { color: #34d399; }
    .card.new .value    { color: #fbbf24; }
    .card.buy .value    { color: #34d399; }
    .card.sell .value   { color: #f87171; }

    .section { padding: 0 40px 40px; }
    .section h2 { font-size: 1.1rem; color: #94a3b8; margin-bottom: 16px; }

    table { width: 100%; border-collapse: collapse; background: #1e293b; border-radius: 12px; overflow: hidden; }
    thead tr { background: #0f172a; }
    th { padding: 14px 16px; text-align: left; font-size: 0.75rem; color: #64748b; text-transform: uppercase; letter-spacing: 1px; }
    td { padding: 14px 16px; font-size: 0.875rem; border-top: 1px solid #334155; }
    tr:hover td { background: #263348; }

    .badge {
      display: inline-block; padding: 3px 10px; border-radius: 20px;
      font-size: 0.75rem; font-weight: 600;
    }
    .badge.FILLED  { background: #064e3b; color: #34d399; }
    .badge.NEW     { background: #451a03; color: #fbbf24; }
    .badge.BUY     { background: #052e16; color: #4ade80; }
    .badge.SELL    { background: #450a0a; color: #f87171; }
    .badge.MARKET  { background: #1e1b4b; color: #a5b4fc; }
    .badge.LIMIT   { background: #1c1917; color: #d6d3d1; }
    .badge.STOP    { background: #2d1b69; color: #c4b5fd; }

    .empty { text-align: center; padding: 60px; color: #475569; font-size: 1rem; }

    .log-box {
      background: #0f172a; border: 1px solid #334155; border-radius: 12px;
      padding: 20px; max-height: 320px; overflow-y: auto;
      font-family: 'Courier New', monospace; font-size: 0.78rem; color: #94a3b8;
      white-space: pre-wrap; word-break: break-all;
    }
    .log-box .err  { color: #f87171; }
    .log-box .info { color: #60a5fa; }
    .log-box .dbg  { color: #475569; }

    .refresh {
      float: right; background: #3b82f6; color: white; border: none;
      padding: 8px 18px; border-radius: 8px; cursor: pointer; font-size: 0.85rem;
    }
    .refresh:hover { background: #2563eb; }
  </style>
</head>
<body>

<header>
  <div>
    <h1>📈 Paper Trading Bot Dashboard</h1>
    <span>Powered by CoinGecko Live Prices &nbsp;|&nbsp; No API key required</span>
  </div>
</header>

<div class="stats">
  <div class="card total">
    <div class="label">Total Orders</div>
    <div class="value">{{ stats.total }}</div>
  </div>
  <div class="card filled">
    <div class="label">Filled</div>
    <div class="value">{{ stats.filled }}</div>
  </div>
  <div class="card new">
    <div class="label">Pending (NEW)</div>
    <div class="value">{{ stats.new }}</div>
  </div>
  <div class="card buy">
    <div class="label">Buy Orders</div>
    <div class="value">{{ stats.buy }}</div>
  </div>
  <div class="card sell">
    <div class="label">Sell Orders</div>
    <div class="value">{{ stats.sell }}</div>
  </div>
</div>

<div class="section">
  <h2>Order History <button class="refresh" onclick="location.reload()">⟳ Refresh</button></h2>
  {% if orders %}
  <table>
    <thead>
      <tr>
        <th>#</th>
        <th>Order ID</th>
        <th>Symbol</th>
        <th>Side</th>
        <th>Type</th>
        <th>Quantity</th>
        <th>Avg Price</th>
        <th>Total Value</th>
        <th>Status</th>
        <th>Timestamp</th>
      </tr>
    </thead>
    <tbody>
      {% for o in orders %}
      <tr>
        <td>{{ loop.index }}</td>
        <td style="font-family:monospace;font-size:0.78rem;color:#64748b">{{ o.orderId }}</td>
        <td><strong>{{ o.symbol }}</strong></td>
        <td><span class="badge {{ o.side }}">{{ o.side }}</span></td>
        <td><span class="badge {{ o.type }}">{{ o.type }}</span></td>
        <td>{{ o.executedQty }}</td>
        <td>${{ "{:,.4f}".format(o.avgPrice) }}</td>
        <td>${{ "{:,.2f}".format(o.totalValue) }}</td>
        <td><span class="badge {{ o.status }}">{{ o.status }}</span></td>
        <td style="color:#64748b;font-size:0.78rem">{{ o.timestamp }}</td>
      </tr>
      {% endfor %}
    </tbody>
  </table>
  {% else %}
  <div class="empty">No orders yet. Run a trade from the CLI to see it here.</div>
  {% endif %}
</div>

<div class="section">
  <h2>Live Log File</h2>
  <div class="log-box">
    {% for line in log_lines %}
      {% if 'ERROR' in line %}<span class="err">{{ line }}</span>
      {% elif 'INFO' in line %}<span class="info">{{ line }}</span>
      {% else %}<span class="dbg">{{ line }}</span>{% endif %}
    {% endfor %}
  </div>
</div>

</body>
</html>
"""


def parse_orders():
    orders = []
    if not os.path.exists(LOG_FILE):
        return orders
    # Match log lines that contain simulated order response dicts
    pattern = re.compile(r"Simulated order response: (\{.*\})")
    with open(LOG_FILE, encoding="utf-8") as f:
        for line in f:
            m = pattern.search(line)
            if m:
                try:
                    raw = m.group(1).replace("'", '"')
                    obj = json.loads(raw)
                    # Convert timestamp ms to readable string
                    import datetime
                    ts = obj.get("timestamp", 0)
                    obj["timestamp"] = datetime.datetime.fromtimestamp(ts / 1000).strftime("%Y-%m-%d %H:%M:%S")
                    orders.append(obj)
                except Exception:
                    pass
    return orders


def read_log_lines():
    if not os.path.exists(LOG_FILE):
        return ["No log file found yet. Run a trade first."]
    with open(LOG_FILE, encoding="utf-8") as f:
        lines = f.readlines()
    return [l.rstrip() for l in lines[-100:]]  # last 100 lines


@app.route("/")
def dashboard():
    orders = parse_orders()
    stats = {
        "total":  len(orders),
        "filled": sum(1 for o in orders if o.get("status") == "FILLED"),
        "new":    sum(1 for o in orders if o.get("status") == "NEW"),
        "buy":    sum(1 for o in orders if o.get("side") == "BUY"),
        "sell":   sum(1 for o in orders if o.get("side") == "SELL"),
    }
    log_lines = read_log_lines()
    return render_template_string(HTML, orders=orders, stats=stats, log_lines=log_lines)


if __name__ == "__main__":
    print("Dashboard running at http://127.0.0.1:5000")
    app.run(debug=False)
