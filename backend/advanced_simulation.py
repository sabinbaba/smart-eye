import random
import numpy as np
from datetime import datetime, timedelta
import threading
import logging

logger = logging.getLogger(__name__)

class AdvancedTrafficSimulator:
    """Advanced traffic simulator with realistic patterns"""
    
    def __init__(self, callback, interval=2):
        self.callback = callback
        self.interval = interval
        self.running = False
        self.thread = None
        self._setup_patterns()
    
    def _setup_patterns(self):
        """Setup realistic traffic patterns"""
        # Normal traffic patterns
        self.benign_ips = [f"192.168.1.{i}" for i in range(1, 50)]
        self.external_ips = [f"203.0.113.{i}" for i in range(1, 30)]
        self.malicious_ips = [f"198.51.100.{i}" for i in range(1, 10)]
        
        # Common ports
        self.web_ports = [80, 443, 8080, 8443]
        self.db_ports = [3306, 5432, 27017]
        self.dns_ports = [53]
        self.ssh_ports = [22, 2222]
        
        # Traffic weights for realistic distribution
        self.traffic_types = {
            'benign': 0.85,      # 85% normal traffic
            'ddos': 0.08,         # 8% DDoS
            'dos_hulk': 0.05,    # 5% DoS Hulk
            'portscan': 0.02     # 2% Port Scans
        }
    
    def start(self):
        """Start simulation"""
        if not self.running:
            self.running = True
            self.thread = threading.Thread(target=self._simulate_loop, daemon=True)
            self.thread.start()
            logger.info("Advanced traffic simulation started")
    
    def stop(self):
        """Stop simulation"""
        self.running = False
    
    def _simulate_loop(self):
        """Main simulation loop"""
        import time
        while self.running:
            try:
                traffic_type = random.choices(
                    list(self.traffic_types.keys()),
                    weights=list(self.traffic_types.values())
                )[0]
                
                packet = self._generate_packet_by_type(traffic_type)
                self.callback(packet)
                time.sleep(self.interval)
            except Exception as e:
                logger.error(f"Error in simulation: {e}")
    
    def _generate_packet_by_type(self, traffic_type):
        """Generate packet based on traffic type"""
        if traffic_type == 'benign':
            return self._generate_benign_traffic()
        elif traffic_type == 'ddos':
            return self._generate_ddos_traffic()
        elif traffic_type == 'dos_hulk':
            return self._generate_dos_hulk_traffic()
        elif traffic_type == 'portscan':
            return self._generate_portscan_traffic()
    
    def _generate_benign_traffic(self):
        """Generate normal benign traffic"""
        return {
            'timestamp': datetime.now().isoformat(),
            'src_ip': random.choice(self.benign_ips),
            'dst_ip': random.choice(self.external_ips),
            'protocol': random.choice(['TCP', 'UDP']),
            'protocol_encoded': 6 if random.random() > 0.5 else 17,
            'dst_port': random.choice(self.web_ports + self.db_ports),
            'flow_duration': random.randint(1000, 60000),
            'total_fwd_packets': random.randint(5, 100),
            'total_bwd_packets': random.randint(5, 100),
            'fwd_packet_length_max': random.randint(100, 1000),
            'fwd_packet_length_min': random.randint(20, 100),
            'fwd_packet_length_mean': random.randint(50, 500),
        }
    
    def _generate_ddos_traffic(self):
        """Generate DDoS attack traffic"""
        return {
            'timestamp': datetime.now().isoformat(),
            'src_ip': random.choice(self.malicious_ips),
            'dst_ip': random.choice(self.benign_ips),
            'protocol': 'TCP',
            'protocol_encoded': 6,
            'dst_port': random.choice([80, 443]),  # Web servers
            'flow_duration': random.randint(100, 5000),
            'total_fwd_packets': random.randint(500, 5000),  # High volume
            'total_bwd_packets': random.randint(0, 100),     # Few responses
            'fwd_packet_length_max': random.randint(50, 500),
            'fwd_packet_length_min': random.randint(20, 50),
            'fwd_packet_length_mean': random.randint(30, 200),
        }
    
    def _generate_dos_hulk_traffic(self):
        """Generate DoS Hulk attack traffic"""
        return {
            'timestamp': datetime.now().isoformat(),
            'src_ip': random.choice(self.malicious_ips),
            'dst_ip': random.choice(self.benign_ips),
            'protocol': 'TCP',
            'protocol_encoded': 6,
            'dst_port': 80,  # HTTP
            'flow_duration': random.randint(500, 10000),
            'total_fwd_packets': random.randint(200, 1000),
            'total_bwd_packets': random.randint(0, 50),
            'fwd_packet_length_max': random.randint(1000, 1500),
            'fwd_packet_length_min': random.randint(500, 1000),
            'fwd_packet_length_mean': random.randint(800, 1200),
        }
    
    def _generate_portscan_traffic(self):
        """Generate port scanning traffic"""
        base_src = random.choice(self.malicious_ips)
        return {
            'timestamp': datetime.now().isoformat(),
            'src_ip': base_src,
            'dst_ip': random.choice(self.benign_ips),
            'protocol': 'TCP',
            'protocol_encoded': 6,
            'dst_port': random.randint(1, 65535),  # Random port
            'flow_duration': random.randint(10, 500),
            'total_fwd_packets': random.randint(1, 5),
            'total_bwd_packets': 0,  # No responses expected
            'fwd_packet_length_max': random.randint(40, 100),
            'fwd_packet_length_min': random.randint(20, 60),
            'fwd_packet_length_mean': random.randint(30, 80),
        }

class TrafficReplaySimulator:
    """Replay traffic from PCAP file"""
    
    def __init__(self, callback, pcap_file=None):
        self.callback = callback
        self.pcap_file = pcap_file
    
    def load_and_replay(self):
        """Load and replay packets from PCAP file"""
        try:
            from scapy.all import rdpcap
            from packet_processor import PacketProcessor
            
            if not self.pcap_file:
                logger.error("No PCAP file specified")
                return
            
            processor = PacketProcessor()
            packets = rdpcap(self.pcap_file)
            
            for packet in packets:
                features = processor.process_scapy_packet(packet)
                if features:
                    self.callback(features)
            
            logger.info(f"Replayed {len(packets)} packets from {self.pcap_file}")
        except ImportError:
            logger.error("Scapy not installed for PCAP replay")
        except Exception as e:
            logger.error(f"Error replaying PCAP: {e}")
