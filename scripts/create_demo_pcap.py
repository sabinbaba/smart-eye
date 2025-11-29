"""
Script to create a demo PCAP file with realistic traffic patterns
Run this to generate sample packets for replay testing
"""

from scapy.all import IP, TCP, UDP, ICMP, wrpcap
import random

def create_demo_pcap(filename='demo_traffic.pcap', num_packets=1000):
    """Create a demo PCAP file"""
    packets = []
    
    # Generate benign traffic
    for i in range(int(num_packets * 0.7)):
        src = f"192.168.1.{random.randint(1, 254)}"
        dst = f"203.0.113.{random.randint(1, 254)}"
        
        if random.random() > 0.3:
            # TCP traffic
            pkt = IP(src=src, dst=dst) / TCP(dport=random.choice([80, 443, 22, 3306]))
        else:
            # UDP traffic
            pkt = IP(src=src, dst=dst) / UDP(dport=53)
        
        packets.append(pkt)
    
    # Generate malicious traffic (DDoS)
    for i in range(int(num_packets * 0.2)):
        src = f"198.51.100.{random.randint(1, 254)}"
        dst = f"192.168.1.{random.randint(1, 50)}"
        pkt = IP(src=src, dst=dst) / TCP(dport=80)
        packets.append(pkt)
    
    # Generate port scans
    for i in range(int(num_packets * 0.1)):
        src = f"198.51.100.{random.randint(1, 20)}"
        dst = f"192.168.1.{random.randint(1, 254)}"
        pkt = IP(src=src, dst=dst) / TCP(dport=random.randint(1, 65535))
        packets.append(pkt)
    
    # Write to file
    wrpcap(filename, packets)
    print(f"Created {filename} with {len(packets)} packets")

if __name__ == '__main__':
    create_demo_pcap()
