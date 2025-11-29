#!/bin/bash

# Run with real packet capture (requires root/sudo)
echo "This script requires root privileges for packet capture."
echo "Starting IDS with real packet capture..."

# Install scapy if not already installed
pip install scapy

# Run with real packet capture on default interface
# Modify 'eth0' to your network interface
# python backend/app_enhanced.py --mode=real --interface=eth0

# Or use advanced simulation mode (no root required)
python backend/app_enhanced.py --mode=advanced

echo "IDS monitoring started on http://localhost:5000"
