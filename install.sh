#!/bin/bash

# IDS Monitoring Dashboard - Installation Script
set -e

echo "================================"
echo "IDS Network Traffic Monitor"
echo "Installation Script"
echo "================================"

# Check Python version
python_version=$(python3 --version 2>&1 | awk '{print $2}')
echo "Python version: $python_version"

# Create virtual environment
echo "Creating virtual environment..."
python3 -m venv venv
source venv/bin/activate

# Upgrade pip
echo "Upgrading pip..."
pip install --upgrade pip

# Install basic dependencies
echo "Installing dependencies..."
pip install -r backend/requirements.txt

# Create necessary directories
echo "Creating directories..."
mkdir -p backend/models
mkdir -p backend/pcap_files
mkdir -p frontend/static/js
mkdir -p frontend/static/css
mkdir -p data

# Initialize database
echo "Initializing database..."
python3 -c "
from backend.database import Database
db = Database('backend/ids_traffic.db')
print('Database initialized successfully')
"

echo ""
echo "================================"
echo "Installation Complete!"
echo "================================"
echo ""
echo "Next steps:"
echo "1. Add your ML model files to backend/models/"
echo "   - fnn_good_classes.h5"
echo "   - scaler_good_classes.pkl"
echo "   - label_encoders_good_classes.pkl"
echo ""
echo "2. Run the application:"
echo "   source venv/bin/activate"
echo "   python backend/app_enhanced.py --mode=advanced"
echo ""
echo "3. Open your browser:"
echo "   http://localhost:5000"
echo ""
