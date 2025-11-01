"""
NIDS Dashboard - Web Interface
Real-time monitoring and visualization
Usage: python dashboard.py
"""

import sys
import os
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from flask import Flask, render_template_string, jsonify, request
from flask_socketio import SocketIO, emit
import threading
import time
from datetime import datetime
from collections import deque
import random
import config
from src.utils import print_banner

app = Flask(__name__)
app.config['SECRET_KEY'] = config.SECRET_KEY
socketio = SocketIO(app, cors_allowed_origins="*")

# Global state
traffic_stats = {
    'total_packets': 0,
    'total_flows': 0,
    'attacks_detected': 0,
    'benign_traffic': 0,
    'bandwidth_usage': 0
}

recent_alerts = deque(maxlen=100)
attack_distribution = {}
traffic_timeline = deque(maxlen=50)

# Simulation flag
simulation_running = False

def simulate_traffic():
    """Simulate network traffic for demonstration"""
    global simulation_running
    
    attack_types = ['BENIGN', 'DDoS', 'PortScan', 'Bot', 'Web Attack', 'Brute Force']
    
    while simulation_running:
        # Update traffic stats
        traffic_stats['total_packets'] += random.randint(10, 100)
        traffic_stats['total_flows'] += random.randint(1, 10)
        traffic_stats['bandwidth_usage'] = random.uniform(10, 100)
        
        # Generate random attack or benign traffic
        if random.random() > 0.7:
            attack_type = random.choice(attack_types[1:])
            traffic_stats['attacks_detected'] += 1
            
            alert = {
                'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'attack_type': attack_type,
                'src_ip': f'192.168.{random.randint(1,255)}.{random.randint(1,255)}',
                'dst_ip': f'10.0.{random.randint(1,255)}.{random.randint(1,255)}',
                'confidence': random.uniform(0.75, 0.99),
                'severity': 'HIGH' if attack_type in ['DDoS', 'Bot'] else 'MEDIUM'
            }
            recent_alerts.append(alert)
            
            # Update attack distribution
            attack_distribution[attack_type] = attack_distribution.get(attack_type, 0) + 1
            
            # Emit alert via WebSocket
            socketio.emit('alert_update', alert)
        else:
            traffic_stats['benign_traffic'] += 1
        
        # Update timeline
        traffic_timeline.append({
            'time': datetime.now().strftime('%H:%M:%S'),
            'packets': traffic_stats['total_packets'],
            'attacks': traffic_stats['attacks_detected']
        })
        
        # Emit updates via WebSocket
        socketio.emit('stats_update', traffic_stats)
        socketio.emit('timeline_update', list(traffic_timeline))
        
        time.sleep(2)

# HTML Template
DASHBOARD_HTML = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>NIDS Dashboard</title>
    <script src="https://cdn.socket.io/4.5.4/socket.io.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/chart.js"></script>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: #333;
            min-height: 100vh;
            padding: 20px;
        }
        .container { max-width: 1400px; margin: 0 auto; }
        header {
            background: rgba(255, 255, 255, 0.95);
            padding: 20px;
            border-radius: 10px;
            margin-bottom: 20px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        }
        h1 {
            color: #667eea;
            font-size: 2em;
            display: flex;
            align-items: center;
            gap: 15px;
        }
        .status-indicator {
            width: 12px;
            height: 12px;
            background: #4ade80;
            border-radius: 50%;
            animation: pulse 2s infinite;
        }
        @keyframes pulse {
            0%, 100% { opacity: 1; }
            50% { opacity: 0.5; }
        }
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
            gap: 20px;
            margin-bottom: 20px;
        }
        .stat-card {
            background: rgba(255, 255, 255, 0.95);
            padding: 25px;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            transition: transform 0.3s;
        }
        .stat-card:hover { transform: translateY(-5px); }
        .stat-value {
            font-size: 2.5em;
            font-weight: bold;
            color: #667eea;
            margin: 10px 0;
        }
        .stat-label {
            color: #666;
            font-size: 0.9em;
            text-transform: uppercase;
            letter-spacing: 1px;
        }
        .charts-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(500px, 1fr));
            gap: 20px;
            margin-bottom: 20px;
        }
        .chart-container {
            background: rgba(255, 255, 255, 0.95);
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
        }
        .chart-container h3 { color: #667eea; margin-bottom: 15px; }
        .alerts-container {
            background: rgba(255, 255, 255, 0.95);
            padding: 20px;
            border-radius: 10px;
            box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
            max-height: 400px;
            overflow-y: auto;
        }
        .alert-item {
            padding: 15px;
            margin-bottom: 10px;
            border-radius: 8px;
            border-left: 4px solid;
            animation: slideIn 0.3s;
        }
        @keyframes slideIn {
            from { opacity: 0; transform: translateX(-20px); }
            to { opacity: 1; transform: translateX(0); }
        }
        .alert-HIGH { background: #fee; border-color: #f44336; }
        .alert-MEDIUM { background: #fff4e5; border-color: #ff9800; }
        .alert-LOW { background: #e8f5e9; border-color: #4caf50; }
        .alert-header {
            display: flex;
            justify-content: space-between;
            font-weight: bold;
            margin-bottom: 5px;
        }
        .controls {
            display: flex;
            gap: 10px;
            margin-top: 10px;
        }
        button {
            background: #667eea;
            color: white;
            border: none;
            padding: 12px 24px;
            border-radius: 6px;
            cursor: pointer;
            font-size: 1em;
            transition: background 0.3s;
        }
        button:hover { background: #5568d3; }
        button:disabled { background: #ccc; cursor: not-allowed; }
        .running { background: #4ade80; }
        .stopped { background: #f44336; }
    </style>
</head>
<body>
    <div class="container">
        <header>
            <h1>
                <div class="status-indicator" id="status-indicator"></div>
                AI-Based Network Intrusion Detection System
            </h1>
            <div class="controls">
                <button id="toggle-btn" onclick="toggleSimulation()">Start Monitoring</button>
                <button onclick="exportAlerts()">Export Alerts</button>
                <button onclick="clearData()">Clear Data</button>
            </div>
        </header>
        
        <div class="stats-grid">
            <div class="stat-card">
                <div class="stat-label">Total Packets</div>
                <div class="stat-value" id="total-packets">0</div>
            </div>
            <div class="stat-card">
                <div class="stat-label">Active Flows</div>
                <div class="stat-value" id="total-flows">0</div>
            </div>
            <div class="stat-card">
                <div class="stat-label">Attacks Detected</div>
                <div class="stat-value" id="attacks-detected">0</div>
            </div>
            <div class="stat-card">
                <div class="stat-label">Bandwidth (MB/s)</div>
                <div class="stat-value" id="bandwidth">0.0</div>
            </div>
        </div>
        
        <div class="charts-grid">
            <div class="chart-container">
                <h3>Traffic Timeline</h3>
                <canvas id="timelineChart"></canvas>
            </div>
            <div class="chart-container">
                <h3>Attack Distribution</h3>
                <canvas id="attackChart"></canvas>
            </div>
        </div>
        
        <div class="alerts-container">
            <h3 style="color: #667eea; margin-bottom: 15px;">Recent Security Alerts</h3>
            <div id="alerts-list"></div>
        </div>
    </div>
    
    <script>
        const socket = io();
        let isRunning = false;
        
        const timelineCtx = document.getElementById('timelineChart').getContext('2d');
        const timelineChart = new Chart(timelineCtx, {
            type: 'line',
            data: {
                labels: [],
                datasets: [{
                    label: 'Total Packets',
                    data: [],
                    borderColor: '#667eea',
                    tension: 0.4,
                    fill: false
                }, {
                    label: 'Attacks',
                    data: [],
                    borderColor: '#f44336',
                    tension: 0.4,
                    fill: false
                }]
            },
            options: { responsive: true, maintainAspectRatio: true }
        });
        
        const attackCtx = document.getElementById('attackChart').getContext('2d');
        const attackChart = new Chart(attackCtx, {
            type: 'doughnut',
            data: {
                labels: [],
                datasets: [{
                    data: [],
                    backgroundColor: ['#f44336', '#ff9800', '#4caf50', '#2196f3', '#9c27b0', '#ff5722']
                }]
            },
            options: { responsive: true, maintainAspectRatio: true }
        });
        
        socket.on('stats_update', function(stats) {
            document.getElementById('total-packets').textContent = stats.total_packets;
            document.getElementById('total-flows').textContent = stats.total_flows;
            document.getElementById('attacks-detected').textContent = stats.attacks_detected;
            document.getElementById('bandwidth').textContent = stats.bandwidth_usage.toFixed(2);
        });
        
        socket.on('timeline_update', function(timeline) {
            timelineChart.data.labels = timeline.map(t => t.time);
            timelineChart.data.datasets[0].data = timeline.map(t => t.packets);
            timelineChart.data.datasets[1].data = timeline.map(t => t.attacks);
            timelineChart.update();
        });
        
        socket.on('alert_update', function(alert) {
            const alertsList = document.getElementById('alerts-list');
            const alertDiv = document.createElement('div');
            alertDiv.className = `alert-item alert-${alert.severity}`;
            alertDiv.innerHTML = `
                <div class="alert-header">
                    <span>🚨 ${alert.attack_type}</span>
                    <span>${alert.timestamp}</span>
                </div>
                <div>Source: ${alert.src_ip} → Destination: ${alert.dst_ip}</div>
                <div>Confidence: ${(alert.confidence * 100).toFixed(2)}% | Severity: ${alert.severity}</div>
            `;
            alertsList.insertBefore(alertDiv, alertsList.firstChild);
            
            // Update attack distribution
            fetch('/api/attack_distribution')
                .then(r => r.json())
                .then(data => {
                    attackChart.data.labels = Object.keys(data);
                    attackChart.data.datasets[0].data = Object.values(data);
                    attackChart.update();
                });
        });
        
        function toggleSimulation() {
            const btn = document.getElementById('toggle-btn');
            const indicator = document.getElementById('status-indicator');
            
            fetch('/api/toggle_simulation', { method: 'POST' })
                .then(r => r.json())
                .then(data => {
                    isRunning = data.running;
                    btn.textContent = isRunning ? 'Stop Monitoring' : 'Start Monitoring';
                    btn.className = isRunning ? 'running' : 'stopped';
                    indicator.style.background = isRunning ? '#4ade80' : '#f44336';
                });
        }
        
        function exportAlerts() {
            fetch('/api/alerts')
                .then(r => r.json())
                .then(data => {
                    const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
                    const url = URL.createObjectURL(blob);
                    const a = document.createElement('a');
                    a.href = url;
                    a.download = 'nids_alerts_' + new Date().toISOString() + '.json';
                    a.click();
                });
        }
        
        function clearData() {
            if (confirm('Clear all monitoring data?')) {
                fetch('/api/clear_data', { method: 'POST' })
                    .then(r => r.json())
                    .then(data => {
                        alert(data.message);
                        location.reload();
                    });
            }
        }
    </script>
</body>
</html>
'''

# Routes
@app.route('/')
def index():
    return render_template_string(DASHBOARD_HTML)

@app.route('/api/stats')
def get_stats():
    return jsonify(traffic_stats)

@app.route('/api/alerts')
def get_alerts():
    return jsonify(list(recent_alerts))

@app.route('/api/attack_distribution')
def get_attack_distribution():
    return jsonify(attack_distribution)

@app.route('/api/timeline')
def get_timeline():
    return jsonify(list(traffic_timeline))

@app.route('/api/toggle_simulation', methods=['POST'])
def toggle_simulation():
    global simulation_running
    
    if not simulation_running:
        simulation_running = True
        thread = threading.Thread(target=simulate_traffic, daemon=True)
        thread.start()
    else:
        simulation_running = False
    
    return jsonify({'running': simulation_running})

@app.route('/api/clear_data', methods=['POST'])
def clear_data():
    global traffic_stats, recent_alerts, attack_distribution, traffic_timeline
    
    traffic_stats = {
        'total_packets': 0,
        'total_flows': 0,
        'attacks_detected': 0,
        'benign_traffic': 0,
        'bandwidth_usage': 0
    }
    recent_alerts.clear()
    attack_distribution.clear()
    traffic_timeline.clear()
    
    return jsonify({'message': 'Data cleared successfully'})

@socketio.on('connect')
def handle_connect():
    print('Client connected')
    emit('connection_response', {'status': 'connected'})

@socketio.on('disconnect')
def handle_disconnect():
    print('Client disconnected')

if __name__ == '__main__':
    print_banner()
    print("\n" + "="*60)
    print("Starting NIDS Dashboard")
    print("="*60)
    print(f"\n🌐 Dashboard URL: http://localhost:{config.FLASK_PORT}")
    print(f"🔧 Debug Mode: {config.DEBUG_MODE}")
    print("\nPress Ctrl+C to stop the server\n")
    
    socketio.run(
        app,
        debug=config.DEBUG_MODE,
        host=config.FLASK_HOST,
        port=config.FLASK_PORT
    )