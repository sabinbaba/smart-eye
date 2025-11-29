from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
from flask_socketio import SocketIO, emit
import threading
import json
import numpy as np
import pickle
import os
from datetime import datetime
import sqlite3
from tensorflow.keras.models import load_model
import logging

# Initialize Flask app
app = Flask(__name__, template_folder='../frontend/templates', static_folder='../frontend/static')
CORS(app)
app.config['SECRET_KEY'] = 'your-secret-key-change-this'
socketio = SocketIO(app, cors_allowed_origins="*")

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Global variables for traffic data
traffic_data = []
class_counters = {'BENIGN': 0, 'DDoS': 0, 'DoS Hulk': 0, 'PortScan': 0}
model = None
scaler = None
label_encoders = None
traffic_lock = threading.Lock()

# Database setup
DB_PATH = 'backend/ids_traffic.db'

def init_database():
    """Initialize SQLite database for historical logging"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS traffic_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            src_ip TEXT,
            dst_ip TEXT,
            protocol TEXT,
            predicted_label TEXT,
            confidence REAL,
            is_malicious INTEGER
        )
    ''')
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS alerts (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            alert_type TEXT,
            message TEXT,
            traffic_id INTEGER,
            FOREIGN KEY(traffic_id) REFERENCES traffic_logs(id)
        )
    ''')
    conn.commit()
    conn.close()

def load_ml_model():
    """Load pre-trained FNN model, scaler, and label encoders"""
    global model, scaler, label_encoders
    try:
        model_path = 'backend/models/fnn_good_classes.h5'
        scaler_path = 'backend/models/scaler_good_classes.pkl'
        encoders_path = 'backend/models/label_encoders_good_classes.pkl'
        
        # Check if files exist
        if not os.path.exists(model_path):
            logger.warning(f"Model file not found at {model_path}. Using mock model.")
            return False
        
        model = load_model(model_path)
        with open(scaler_path, 'rb') as f:
            scaler = pickle.load(f)
        with open(encoders_path, 'rb') as f:
            label_encoders = pickle.load(f)
        
        logger.info("ML model loaded successfully")
        return True
    except Exception as e:
        logger.error(f"Error loading model: {e}")
        return False

def preprocess_traffic(traffic_dict):
    """Preprocess traffic data for model prediction"""
    try:
        # Extract features (adjust based on your actual feature list)
        features = np.array([[
            traffic_dict.get('dst_port', 0),
            traffic_dict.get('protocol', 0),
            traffic_dict.get('flow_duration', 0),
            traffic_dict.get('total_fwd_packets', 0),
            traffic_dict.get('total_bwd_packets', 0),
            traffic_dict.get('fwd_packet_length_max', 0),
            traffic_dict.get('fwd_packet_length_min', 0),
            traffic_dict.get('fwd_packet_length_mean', 0),
        ]])
        
        # Scale features
        if scaler:
            features = scaler.transform(features)
        
        return features
    except Exception as e:
        logger.error(f"Error preprocessing traffic: {e}")
        return None

def predict_traffic_class(traffic_dict):
    """Predict traffic class using FNN model"""
    try:
        features = preprocess_traffic(traffic_dict)
        if features is None:
            return 'UNKNOWN', 0.0
        
        if model:
            prediction = model.predict(features, verbose=0)
            predicted_class_idx = np.argmax(prediction)
            confidence = float(np.max(prediction))
            
            classes = ['BENIGN', 'DDoS', 'DoS Hulk', 'PortScan']
            predicted_label = classes[predicted_class_idx]
        else:
            # Fallback for demo (when model is not loaded)
            predicted_label = np.random.choice(['BENIGN', 'DDoS', 'DoS Hulk', 'PortScan'])
            confidence = np.random.uniform(0.7, 0.99)
        
        return predicted_label, confidence
    except Exception as e:
        logger.error(f"Error predicting traffic: {e}")
        return 'UNKNOWN', 0.0

def log_traffic_to_db(timestamp, src_ip, dst_ip, protocol, predicted_label, confidence):
    """Log traffic data to database"""
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        is_malicious = 0 if predicted_label == 'BENIGN' else 1
        
        cursor.execute('''
            INSERT INTO traffic_logs 
            (timestamp, src_ip, dst_ip, protocol, predicted_label, confidence, is_malicious)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', (timestamp, src_ip, dst_ip, protocol, predicted_label, confidence, is_malicious))
        
        traffic_id = cursor.lastrowid
        
        # Create alert if malicious
        if is_malicious and confidence > 0.8:
            cursor.execute('''
                INSERT INTO alerts (timestamp, alert_type, message, traffic_id)
                VALUES (?, ?, ?, ?)
            ''', (timestamp, predicted_label, f'Detected {predicted_label} traffic from {src_ip}', traffic_id))
        
        conn.commit()
        conn.close()
        return traffic_id
    except Exception as e:
        logger.error(f"Error logging to database: {e}")
        return None

# Routes
@app.route('/')
def index():
    """Serve main dashboard"""
    return render_template('index.html')

@app.route('/api/stats')
def get_stats():
    """Get current traffic statistics"""
    with traffic_lock:
        return jsonify({
            'class_counters': class_counters,
            'total_traffic': sum(class_counters.values()),
            'model_status': 'loaded' if model else 'demo_mode'
        })

@app.route('/api/traffic-history')
def get_traffic_history():
    """Get historical traffic data from database"""
    try:
        limit = request.args.get('limit', 100, type=int)
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT timestamp, src_ip, dst_ip, protocol, predicted_label, confidence
            FROM traffic_logs
            ORDER BY id DESC
            LIMIT ?
        ''', (limit,))
        
        columns = [description[0] for description in cursor.description]
        traffic_list = [dict(zip(columns, row)) for row in cursor.fetchall()]
        conn.close()
        
        return jsonify(traffic_list)
    except Exception as e:
        logger.error(f"Error fetching traffic history: {e}")
        return jsonify([])

@app.route('/api/alerts')
def get_alerts():
    """Get recent alerts"""
    try:
        limit = request.args.get('limit', 50, type=int)
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        cursor.execute('''
            SELECT timestamp, alert_type, message
            FROM alerts
            ORDER BY id DESC
            LIMIT ?
        ''', (limit,))
        
        columns = [description[0] for description in cursor.description]
        alerts = [dict(zip(columns, row)) for row in cursor.fetchall()]
        conn.close()
        
        return jsonify(alerts)
    except Exception as e:
        logger.error(f"Error fetching alerts: {e}")
        return jsonify([])

# WebSocket events
@socketio.on('connect')
def handle_connect():
    """Handle client connection"""
    logger.info("Client connected")
    emit('response', {'data': 'Connected to IDS monitoring server'})

@socketio.on('disconnect')
def handle_disconnect():
    """Handle client disconnection"""
    logger.info("Client disconnected")

@socketio.on('request_update')
def handle_request_update():
    """Send current stats to client"""
    with traffic_lock:
        emit('stats_update', {
            'class_counters': class_counters,
            'total_traffic': sum(class_counters.values())
        })

def simulate_traffic():
    """Simulate live network traffic for demonstration"""
    import random
    
    protocols = ['TCP', 'UDP', 'ICMP']
    ip_octets = [f"{random.randint(1, 255)}.{random.randint(0, 255)}.{random.randint(0, 255)}.{random.randint(0, 255)}" 
                 for _ in range(20)]
    
    while True:
        # Generate simulated traffic
        traffic_packet = {
            'timestamp': datetime.now().isoformat(),
            'src_ip': random.choice(ip_octets),
            'dst_ip': random.choice(ip_octets),
            'protocol': random.choice(protocols),
            'dst_port': random.choice([20, 21, 22, 23, 25, 53, 80, 443, 8080, 3306, 5432]),
            'flow_duration': random.randint(100, 10000),
            'total_fwd_packets': random.randint(1, 100),
            'total_bwd_packets': random.randint(0, 100),
            'fwd_packet_length_max': random.randint(100, 1500),
            'fwd_packet_length_min': random.randint(20, 100),
            'fwd_packet_length_mean': random.randint(50, 500),
        }
        
        # Predict class
        predicted_label, confidence = predict_traffic_class(traffic_packet)
        
        # Update counters
        with traffic_lock:
            class_counters[predicted_label] = class_counters.get(predicted_label, 0) + 1
            
            # Keep only recent traffic
            if len(traffic_data) > 1000:
                traffic_data.pop(0)
            
            traffic_data.append({
                'timestamp': traffic_packet['timestamp'],
                'src_ip': traffic_packet['src_ip'],
                'dst_ip': traffic_packet['dst_ip'],
                'protocol': traffic_packet['protocol'],
                'predicted_label': predicted_label,
                'confidence': round(confidence, 3),
                'is_malicious': predicted_label != 'BENIGN'
            })
        
        # Log to database
        log_traffic_to_db(
            traffic_packet['timestamp'],
            traffic_packet['src_ip'],
            traffic_packet['dst_ip'],
            traffic_packet['protocol'],
            predicted_label,
            confidence
        )
        
        # Emit to all connected clients
        socketio.emit('traffic_update', {
            'traffic': traffic_data[-1],
            'class_counters': class_counters,
            'total_traffic': sum(class_counters.values())
        })
        
        # Simulate every 2 seconds
        threading.Event().wait(2)

if __name__ == '__main__':
    # Initialize
    init_database()
    load_ml_model()
    
    # Start traffic simulation thread
    traffic_thread = threading.Thread(target=simulate_traffic, daemon=True)
    traffic_thread.start()
    
    # Run Flask-SocketIO server
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)
