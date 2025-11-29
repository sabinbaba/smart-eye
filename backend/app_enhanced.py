# Replace the main app.py with this updated version that uses the modular components

from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
from flask_socketio import SocketIO, emit
import threading
import logging
from datetime import datetime

from config import Config
from ml_model import MLModelManager
from database import Database
from traffic_generator import TrafficGenerator

# Initialize
app = Flask(__name__, template_folder='../frontend/templates', static_folder='../frontend/static')
app.config.from_object(Config)
CORS(app)
socketio = SocketIO(app, cors_allowed_origins="*")

# Setup logging
logging.basicConfig(level=Config.LOG_LEVEL)
logger = logging.getLogger(__name__)

# Initialize components
db = Database('backend/ids_traffic.db')
ml_manager = MLModelManager(Config.MODEL_PATH, Config.SCALER_PATH, Config.ENCODERS_PATH)

# Global state
traffic_data = []
class_counters = {cls: 0 for cls in Config.TRAFFIC_CLASSES}
traffic_lock = threading.Lock()

# Traffic generator
def on_traffic_packet(packet):
    """Callback for traffic generation"""
    global traffic_data, class_counters
    
    try:
        # Predict
        predicted_label, confidence = ml_manager.predict(packet)
        
        with traffic_lock:
            # Update counters
            class_counters[predicted_label] = class_counters.get(predicted_label, 0) + 1
            
            # Keep buffer size
            if len(traffic_data) > Config.TRAFFIC_BUFFER_SIZE:
                traffic_data.pop(0)
            
            traffic_entry = {
                'timestamp': packet['timestamp'],
                'src_ip': packet['src_ip'],
                'dst_ip': packet['dst_ip'],
                'protocol': packet['protocol'],
                'predicted_label': predicted_label,
                'confidence': round(confidence, 3),
                'is_malicious': predicted_label != 'BENIGN'
            }
            traffic_data.append(traffic_entry)
        
        # Log to database
        traffic_id = db.log_traffic(
            packet['timestamp'],
            packet['src_ip'],
            packet['dst_ip'],
            packet['protocol'],
            predicted_label,
            confidence
        )
        
        # Create alert if needed
        if predicted_label != 'BENIGN' and confidence > Config.CONFIDENCE_THRESHOLD:
            severity = 'high' if confidence > 0.95 else 'medium'
            db.create_alert(
                datetime.now().isoformat(),
                predicted_label,
                f'Detected {predicted_label} traffic from {packet["src_ip"]} to {packet["dst_ip"]}',
                traffic_id,
                severity
            )
            
            # Emit alert to clients
            socketio.emit('new_alert', {
                'alert_type': predicted_label,
                'severity': severity,
                'confidence': confidence,
                'src_ip': packet['src_ip']
            })
        
        # Emit traffic update to clients
        socketio.emit('traffic_update', {
            'traffic': traffic_entry,
            'class_counters': class_counters,
            'total_traffic': sum(class_counters.values())
        })
    
    except Exception as e:
        logger.error(f"Error processing packet: {e}")

traffic_generator = TrafficGenerator(on_traffic_packet, Config.SIMULATION_INTERVAL)

# Routes
@app.route('/')
def index():
    return render_template('index.html')

@app.route('/api/stats')
def get_stats():
    with traffic_lock:
        return jsonify({
            'class_counters': class_counters,
            'total_traffic': sum(class_counters.values()),
            'model_status': ml_manager.get_status()
        })

@app.route('/api/traffic-history')
def get_traffic_history():
    limit = request.args.get('limit', 100, type=int)
    offset = request.args.get('offset', 0, type=int)
    return jsonify(db.get_traffic_history(limit, offset))

@app.route('/api/alerts')
def get_alerts():
    limit = request.args.get('limit', 50, type=int)
    return jsonify(db.get_alerts(limit))

@app.route('/api/statistics')
def get_statistics():
    time_range = request.args.get('time_range', 3600, type=int)
    return jsonify(db.get_statistics(time_range))

# WebSocket events
@socketio.on('connect')
def handle_connect():
    logger.info("Client connected")
    emit('response', {
        'data': 'Connected to IDS monitoring',
        'model_status': ml_manager.get_status()
    })

@socketio.on('request_stats')
def handle_stats_request():
    with traffic_lock:
        emit('stats_update', {
            'class_counters': class_counters,
            'total_traffic': sum(class_counters.values())
        })

@socketio.on('cleanup_data')
def handle_cleanup():
    db.cleanup_old_data(30)
    emit('response', {'data': 'Database cleanup completed'})

if __name__ == '__main__':
    traffic_generator.start()
    socketio.run(app, debug=True, host='0.0.0.0', port=5000)
