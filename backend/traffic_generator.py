import threading
import random
import numpy as np
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class TrafficGenerator:
    """Generates simulated network traffic for demonstration"""
    
    def __init__(self, callback, interval=2):
        self.callback = callback
        self.interval = interval
        self.running = False
        self.thread = None
        self._setup_data()
    
    def _setup_data(self):
        """Setup data for simulation"""
        self.protocols = ['TCP', 'UDP', 'ICMP', 'HTTP', 'HTTPS', 'DNS']
        self.ips = [f"{random.randint(1, 255)}.{random.randint(0, 255)}.{random.randint(0, 255)}.{random.randint(0, 255)}" 
                    for _ in range(50)]
        self.ports = [20, 21, 22, 23, 25, 53, 80, 443, 3306, 5432, 8080, 8443, 9200, 27017]
    
    def start(self):
        """Start traffic generation"""
        if not self.running:
            self.running = True
            self.thread = threading.Thread(target=self._generate_loop, daemon=True)
            self.thread.start()
            logger.info("Traffic generator started")
    
    def stop(self):
        """Stop traffic generation"""
        self.running = False
        logger.info("Traffic generator stopped")
    
    def _generate_loop(self):
        """Main traffic generation loop"""
        import time
        while self.running:
            try:
                packet = self._generate_packet()
                self.callback(packet)
                time.sleep(self.interval)
            except Exception as e:
                logger.error(f"Error in traffic generation loop: {e}")
    
    def _generate_packet(self):
        """Generate a simulated network packet"""
        return {
            'timestamp': datetime.now().isoformat(),
            'src_ip': random.choice(self.ips),
            'dst_ip': random.choice(self.ips),
            'protocol': random.choice(self.protocols),
            'dst_port': random.choice(self.ports),
            'protocol_encoded': random.randint(0, 10),
            'flow_duration': random.randint(100, 10000),
            'total_fwd_packets': random.randint(1, 200),
            'total_bwd_packets': random.randint(0, 200),
            'fwd_packet_length_max': random.randint(100, 1500),
            'fwd_packet_length_min': random.randint(20, 100),
            'fwd_packet_length_mean': random.randint(50, 500),
        }
