# IDS Network Traffic Monitoring - Deployment Guide

## Table of Contents
1. [Local Development Setup](#local-development-setup)
2. [Docker Deployment](#docker-deployment)
3. [Production Deployment](#production-deployment)
4. [Model Integration](#model-integration)
5. [Monitoring & Maintenance](#monitoring--maintenance)

## Local Development Setup

### Prerequisites
- Python 3.9 or higher
- pip package manager
- Git

### Quick Start

1. **Clone the repository**
   \`\`\`bash
   git clone <repository-url>
   cd ids-monitoring-dashboard
   \`\`\`

2. **Run installation script**
   \`\`\`bash
   chmod +x install.sh
   ./install.sh
   \`\`\`

3. **Add your ML model files**
   \`\`\`bash
   cp fnn_good_classes.h5 backend/models/
   cp scaler_good_classes.pkl backend/models/
   cp label_encoders_good_classes.pkl backend/models/
   \`\`\`

4. **Start the application**
   \`\`\`bash
   source venv/bin/activate
   python backend/app_enhanced.py --mode=advanced
   \`\`\`

5. **Access the dashboard**
   Open your browser and navigate to: `http://localhost:5000`

### Development Modes

\`\`\`bash
# Demo mode (simple random traffic, no dependencies)
python backend/app_enhanced.py --mode=demo

# Advanced mode (realistic attack scenarios)
python backend/app_enhanced.py --mode=advanced

# Real packet capture (requires root)
sudo python backend/app_enhanced.py --mode=real --interface=eth0

# PCAP file replay
python backend/app_enhanced.py --mode=replay --pcap-file=traffic.pcap
\`\`\`

## Docker Deployment

### Quick Start with Docker

1. **Build the image**
   \`\`\`bash
   docker build -f Dockerfile-advanced -t ids-monitor:latest .
   \`\`\`

2. **Run the container**
   \`\`\`bash
   docker run -p 5000:5000 \
     -v $(pwd)/backend/models:/app/backend/models \
     -v ids_db:/app/backend \
     ids-monitor:latest
   \`\`\`

3. **Access the dashboard**
   Navigate to: `http://localhost:5000`

### Docker Compose

1. **Start services**
   \`\`\`bash
   docker-compose up -d
   \`\`\`

2. **View logs**
   \`\`\`bash
   docker-compose logs -f ids-monitor
   \`\`\`

3. **Stop services**
   \`\`\`bash
   docker-compose down
   \`\`\`

### Multi-Node Deployment

For production deployments with database:

\`\`\`bash
docker-compose --profile with-db up -d
\`\`\`

This includes PostgreSQL for scalable data storage.

## Production Deployment

### Gunicorn + Nginx Setup

1. **Install production dependencies**
   \`\`\`bash
   pip install gunicorn gevent
   \`\`\`

2. **Start Gunicorn server**
   \`\`\`bash
   chmod +x run-production.sh
   ./run-production.sh
   \`\`\`

3. **Configure Nginx**
   \`\`\`bash
   sudo cp nginx.conf /etc/nginx/sites-available/ids-monitor
   sudo ln -s /etc/nginx/sites-available/ids-monitor /etc/nginx/sites-enabled/
   sudo nginx -t
   sudo systemctl reload nginx
   \`\`\`

### Systemd Service

Create `/etc/systemd/system/ids-monitor.service`:

\`\`\`ini
[Unit]
Description=IDS Network Traffic Monitor
After=network.target

[Service]
Type=notify
User=www-data
WorkingDirectory=/opt/ids-monitor
Environment="PATH=/opt/ids-monitor/venv/bin"
ExecStart=/opt/ids-monitor/venv/bin/gunicorn \
    --workers=4 \
    --bind=127.0.0.1:5000 \
    backend.app_enhanced:app
Restart=on-failure
RestartSec=10

[Install]
WantedBy=multi-user.target
\`\`\`

Enable and start:
\`\`\`bash
sudo systemctl daemon-reload
sudo systemctl enable ids-monitor
sudo systemctl start ids-monitor
\`\`\`

## Model Integration

### Your Trained Model Files

Place these files in `backend/models/`:

\`\`\`
backend/models/
├── fnn_good_classes.h5          # Trained FNN model
├── scaler_good_classes.pkl      # Feature scaler
└── label_encoders_good_classes.pkl # Label encoders
\`\`\`

### Feature Configuration

Update the `preprocess_traffic()` function in `backend/ml_model.py` to match your model's expected features:

\`\`\`python
def preprocess_traffic(self, traffic_dict):
    features = np.array([[
        traffic_dict.get('dst_port', 0),
        traffic_dict.get('protocol_encoded', 0),
        traffic_dict.get('flow_duration', 0),
        # ... add all your model's features in correct order
    ]])
    
    if self.scaler:
        features = self.scaler.transform(features)
    
    return features
\`\`\`

### Testing Your Model

\`\`\`python
from backend.ml_model import MLModelManager

manager = MLModelManager('backend/models/fnn_good_classes.h5',
                        'backend/models/scaler_good_classes.pkl',
                        'backend/models/label_encoders_good_classes.pkl')

test_traffic = {
    'dst_port': 80,
    'protocol_encoded': 6,
    # ... add all required features
}

predicted_label, confidence = manager.predict(test_traffic)
print(f"Prediction: {predicted_label} ({confidence:.2%} confidence)")
\`\`\`

## Monitoring & Maintenance

### Log Files

\`\`\`bash
# View application logs
tail -f backend/ids_traffic.log

# View Docker logs
docker-compose logs -f ids-monitor

# View Nginx logs
sudo tail -f /var/log/nginx/error.log
sudo tail -f /var/log/nginx/access.log
\`\`\`

### Database Maintenance

\`\`\`python
from backend.database import Database

db = Database('backend/ids_traffic.db')

# Clean up old data (keep last 30 days)
db.cleanup_old_data(days=30)

# Get statistics
stats = db.get_statistics(time_range_seconds=86400)
print(f"Today's traffic: {stats}")
\`\`\`

### Performance Monitoring

Monitor resource usage:
\`\`\`bash
# Docker
docker stats ids-monitor

# System
top -p $(pgrep -f gunicorn)
\`\`\`

### Backup & Recovery

\`\`\`bash
# Backup database
cp backend/ids_traffic.db backup/ids_traffic_$(date +%Y%m%d_%H%M%S).db

# Backup models
tar -czf backup/models_$(date +%Y%m%d).tar.gz backend/models/

# Export traffic data
sqlite3 backend/ids_traffic.db "SELECT * FROM traffic_logs;" > backup/traffic_export.csv
\`\`\`

## Troubleshooting

### Model Not Loading

\`\`\`bash
# Check if model files exist
ls -la backend/models/

# Test model loading
python3 -c "
from backend.ml_model import MLModelManager
m = MLModelManager('backend/models/fnn_good_classes.h5',
                   'backend/models/scaler_good_classes.pkl',
                   'backend/models/label_encoders_good_classes.pkl')
print('Model status:', m.get_status())
"
\`\`\`

### WebSocket Connection Issues

\`\`\`bash
# Check if port 5000 is open
netstat -tulpn | grep 5000

# Test connection
curl -i -N -H "Connection: Upgrade" -H "Upgrade: websocket" http://localhost:5000/socket.io/
\`\`\`

### High Memory Usage

1. Reduce traffic buffer size in `config.py`:
   \`\`\`python
   TRAFFIC_BUFFER_SIZE = 500  # Default: 1000
   \`\`\`

2. Enable automatic data cleanup:
   \`\`\`python
   db.cleanup_old_data(days=7)  # Keep only 7 days
   \`\`\`

3. Reduce worker count in production:
   \`\`\`bash
   gunicorn --workers=2 backend.app_enhanced:app
   \`\`\`

## Security Recommendations

1. **Change default secret key** in `config.py`:
   \`\`\`python
   SECRET_KEY = 'your-secure-random-key'
   \`\`\`

2. **Enable SSL/TLS** (see nginx.conf example)

3. **Use firewall** to restrict access:
   \`\`\`bash
   sudo ufw allow 22/tcp
   sudo ufw allow 80/tcp
   sudo ufw allow 443/tcp
   sudo ufw enable
   \`\`\`

4. **Implement authentication** for sensitive endpoints

5. **Regular backups** of model files and database

## Support & Troubleshooting

For detailed logs, enable debug mode:
\`\`\`python
# In config.py
LOG_LEVEL = 'DEBUG'
\`\`\`

Check GitHub issues or contact support for additional help.
