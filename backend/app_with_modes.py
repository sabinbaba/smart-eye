"""
Enhanced Flask app with multiple traffic modes:
- demo: Simple random traffic simulation
- advanced: Realistic traffic patterns with attack scenarios
- real: Real packet capture using Scapy (requires root)
- replay: Replay traffic from PCAP file
"""

from flask import Flask, render_template, jsonify, request
from flask_cors import CORS
from flask_socketio import SocketIO, emit
import argparse
import logging
import sys

from config import Config
from ml_model import MLModelManager
from database import Database
from traffic_generator import TrafficGenerator
from advanced_simulation import AdvancedTrafficSimulator, TrafficReplaySimulator
from packet_processor import RealTimePacketCapture

# ... rest of app code ...

def create_app(mode='demo', interface=None, pcap_file=None):
    """Create Flask app with specified traffic mode"""
    
    app = Flask(__name__)
    app.config.from_object(Config)
    CORS(app)
    socketio = SocketIO(app)
    
    logging.basicConfig(level=Config.LOG_LEVEL)
    logger = logging.getLogger(__name__)
    
    # Initialize components
    db = Database('backend/ids_traffic.db')
    ml_manager = MLModelManager(Config.MODEL_PATH, Config.SCALER_PATH, Config.ENCODERS_PATH)
    
    # Global state
    traffic_data = []
    class_counters = {cls: 0 for cls in Config.TRAFFIC_CLASSES}
    import threading
    traffic_lock = threading.Lock()
    
    # ... (existing callback and routes) ...
    
    def on_traffic_packet(packet):
        """Process traffic packet"""
        pass
    
    # Initialize traffic source based on mode
    if mode == 'demo':
        traffic_source = TrafficGenerator(on_traffic_packet, Config.SIMULATION_INTERVAL)
    elif mode == 'advanced':
        traffic_source = AdvancedTrafficSimulator(on_traffic_packet, Config.SIMULATION_INTERVAL)
    elif mode == 'real':
        traffic_source = RealTimePacketCapture(on_traffic_packet, interface)
    elif mode == 'replay':
        traffic_source = TrafficReplaySimulator(on_traffic_packet, pcap_file)
    else:
        logger.error(f"Unknown mode: {mode}")
        traffic_source = TrafficGenerator(on_traffic_packet, Config.SIMULATION_INTERVAL)
    
    traffic_source.start()
    
    # ... rest of app code ...
    
    return app, socketio

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='IDS Traffic Monitoring Dashboard')
    parser.add_argument('--mode', choices=['demo', 'advanced', 'real', 'replay'],
                       default='demo', help='Traffic source mode')
    parser.add_argument('--interface', default=None, help='Network interface for real capture')
    parser.add_argument('--pcap-file', default=None, help='PCAP file for replay mode')
    parser.add_argument('--port', type=int, default=5000, help='Port to run on')
    parser.add_argument('--host', default='0.0.0.0', help='Host to bind to')
    
    args = parser.parse_args()
    
    app, socketio = create_app(args.mode, args.interface, args.pcap_file)
    socketio.run(app, host=args.host, port=args.port, debug=True)
