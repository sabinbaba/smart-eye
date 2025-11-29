import logging
from scapy.all import IP, TCP, UDP, ICMP
from typing import Dict, Optional

logger = logging.getLogger(__name__)

class PacketProcessor:
    """Process real network packets and extract features"""
    
    PROTOCOL_MAP = {
        'TCP': 6,
        'UDP': 17,
        'ICMP': 1,
        'HTTP': 6,  # Uses TCP
        'HTTPS': 6,  # Uses TCP
        'DNS': 17  # Uses UDP
    }
    
    def __init__(self):
        self.flow_cache = {}  # Track flows for statistics
    
    def process_scapy_packet(self, packet) -> Optional[Dict]:
        """Extract features from Scapy packet"""
        try:
            if not packet.haslayer(IP):
                return None
            
            ip_layer = packet[IP]
            src_ip = ip_layer.src
            dst_ip = ip_layer.dst
            protocol = ip_layer.proto
            protocol_name = self._get_protocol_name(protocol)
            
            dst_port = 0
            if packet.haslayer(TCP):
                dst_port = packet[TCP].dport
            elif packet.haslayer(UDP):
                dst_port = packet[UDP].dport
            
            # Create feature dict
            features = {
                'timestamp': __import__('datetime').datetime.now().isoformat(),
                'src_ip': src_ip,
                'dst_ip': dst_ip,
                'protocol': protocol_name,
                'protocol_encoded': protocol,
                'dst_port': dst_port,
                'packet_length': len(packet),
                'flow_duration': 0,
                'total_fwd_packets': 1,
                'total_bwd_packets': 0,
                'fwd_packet_length_max': len(packet),
                'fwd_packet_length_min': len(packet),
                'fwd_packet_length_mean': len(packet),
            }
            
            return features
        except Exception as e:
            logger.error(f"Error processing packet: {e}")
            return None
    
    def _get_protocol_name(self, proto_num: int) -> str:
        """Convert protocol number to name"""
        proto_map = {6: 'TCP', 17: 'UDP', 1: 'ICMP'}
        return proto_map.get(proto_num, 'OTHER')

class RealTimePacketCapture:
    """Capture real network packets using Scapy"""
    
    def __init__(self, callback, interface=None, packet_filter='ip'):
        self.callback = callback
        self.interface = interface
        self.packet_filter = packet_filter
        self.processor = PacketProcessor()
        self.running = False
    
    def start(self):
        """Start packet capture"""
        try:
            from scapy.all import sniff
            import threading
            
            self.running = True
            thread = threading.Thread(
                target=self._capture_loop,
                daemon=True
            )
            thread.start()
            logger.info(f"Packet capture started on {self.interface or 'default interface'}")
        except ImportError:
            logger.error("Scapy not installed. Cannot capture real packets.")
    
    def _capture_loop(self):
        """Main packet capture loop"""
        try:
            from scapy.all import sniff
            
            sniff(
                prn=self._packet_handler,
                filter=self.packet_filter,
                iface=self.interface,
                store=False
            )
        except Exception as e:
            logger.error(f"Error in packet capture: {e}")
    
    def _packet_handler(self, packet):
        """Handle captured packet"""
        features = self.processor.process_scapy_packet(packet)
        if features:
            self.callback(features)
    
    def stop(self):
        """Stop packet capture"""
        self.running = False
        logger.info("Packet capture stopped")
