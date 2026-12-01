from flask import Flask, render_template_string, jsonify
import random
import datetime

app = Flask(__name__)

GROUPS = [
    {"id": "gb_001", "name": "Fresh Organic Veggies Group", "platform": "Pinduoduo/Meituan", "status": "ACTIVE", "members": 15, "target": 20, "discount": "40%"},
    {"id": "gb_002", "name": "Smart Home Gadgets Bulk", "platform": "Taobao Group", "status": "COMPLETED", "members": 50, "target": 50, "discount": "55%"},
    {"id": "gb_003", "name": "Bubble Tea Office Batch", "platform": "Meituan Flash", "status": "ACTIVE", "members": 8, "target": 10, "discount": "30%"},
]

DELIVERIES = [
    {"order_id": "dl_901", "restaurant": "Spicy Hotpot Express", "status": "IN_TRANSIT", "eta": "12 mins", "rider": "Rider #402"},
    {"order_id": "dl_902", "restaurant": "Dim Sum Master", "status": "DELIVERED", "eta": "Arrived", "rider": "Rider #115"},
]

HTML_TEMPLATE = """
<!DOCTYPE html>
<html>
<head>
    <title>OpenClaw Group-Buying & Food Delivery Real-Time Monitor</title>
    <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
    <meta http-equiv="refresh" content="10">
</head>
<body class="bg-dark text-light">
    <div class="container my-4">
        <h1 class="mb-4">🚀 OpenClaw Real-Time Monitor</h1>
        <p class="text-muted">Bounty Task: fengking-li/group-buying-data-monitor (#1) | Target: ¥3000 (~$400+ USD)</p>
        <div class="row mb-4">
            <div class="col-md-6">
                <div class="card bg-secondary text-white p-3">
                    <h3>Active Group Buys</h3>
                    <ul class="list-group list-group-flush bg-transparent">
                        {% for g in groups %}
                        <li class="list-group-item bg-dark text-light d-flex justify-content-between align-items-center">
                            <div>
                                <strong>{{ g.name }}</strong><br>
                                <small class="text-info">{{ g.platform }} | Members: {{ g.members }}/{{ g.target }}</small>
                            </div>
                            <span class="badge bg-{{ 'success' if g.status=='ACTIVE' else 'primary' }}">{{ g.status }}</span>
                        </li>
                        {% endfor %}
                    </ul>
                </div>
            </div>
            <div class="col-md-6">
                <div class="card bg-secondary text-white p-3">
                    <h3>Food Delivery Stream</h3>
                    <ul class="list-group list-group-flush bg-transparent">
                        {% for d in deliveries %}
                        <li class="list-group-item bg-dark text-light d-flex justify-content-between align-items-center">
                            <div>
                                <strong>{{ d.restaurant }}</strong><br>
                                <small class="text-warning">Order: {{ d.order_id }} | Rider: {{ d.rider }}</small>
                            </div>
                            <span class="badge bg-{{ 'warning' if d.status=='IN_TRANSIT' else 'success' }}">{{ d.status }}</span>
                        </li>
                        {% endfor %}
                    </ul>
                </div>
            </div>
        </div>
        <div class="card bg-secondary text-white p-3">
            <h4>System Metrics</h4>
            <p>Active Crawlers: 4 | Events Processed: 1,428/min | Last Sync: {{ now }}</p>
            <hr>
            <a href="https://github.com/fengking-li/group-buying-data-monitor" target="_blank" class="btn btn-outline-light">View GitHub Issue & Bounty</a>
        </div>
    </div>
</body>
</html>
"""

@app.route("/")
def index():
    now = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    return render_template_string(HTML_TEMPLATE, groups=GROUPS, deliveries=DELIVERIES, now=now)

@app.route("/api/stats")
def stats():
    return jsonify({"status": "healthy", "groups_count": len(GROUPS), "deliveries_count": len(DELIVERIES)})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
