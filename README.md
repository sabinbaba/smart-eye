# IDS Network Traffic Monitoring Dashboard

A real-time network traffic monitoring web application for Intrusion Detection Systems (IDS) using a trained FNN machine learning model.

## Features

✅ **Live Traffic Monitoring** - Real-time network traffic display with prediction labels  
✅ **ML Model Integration** - Pre-trained FNN model for traffic classification  
✅ **Interactive Dashboard** - Beautiful UI with live charts and statistics  
✅ **WebSocket Communication** - Real-time updates using Socket.IO  
✅ **Historical Data Logging** - SQLite database for traffic analysis  
✅ **Alert System** - Automatic alerts for malicious traffic  
✅ **Responsive Design** - Works on desktop and mobile devices  

## Supported Traffic Classes

- **BENIGN** - Normal, legitimate traffic
- **DDoS** - Distributed Denial of Service attacks
- **DoS Hulk** - Denial of Service attacks (Hulk variant)
- **PortScan** - Network port scanning activities

## Project Structure

\`\`\`
├── backend/
│   ├── app.py                 # Flask application
│   ├── requirements.txt        # Python dependencies
│   ├── ids_traffic.db         # SQLite database (created on first run)
│   └── models/
│       ├── fnn_good_classes.h5              # Your trained FNN model
│       ├── scaler_good_classes.pkl          # Feature scaler
│       └── label_encoders_good_classes.pkl  # Label encoders
├── frontend/
│   ├── templates/
│   │   └── index.html         # Dashboard HTML
│   └── static/
│       ├── css/
│       │   └── style.css      # Dashboard styles
│       └── js/
│           └── dashboard.js   # Frontend logic and WebSockets
├── Dockerfile
├── run.sh
└── README.md
\`\`\`

## Installation & Setup

### Prerequisites
- Python 3.9+
- Flask & Flask-SocketIO
- TensorFlow/Keras
- Modern web browser

### Quick Start

1. **Clone/Download the project**
   \`\`\`bash
   cd ids-monitoring-dashboard
   \`\`\`

2. **Add your ML model files**
   \`\`\`bash
   # Place these files in backend/models/ directory:
   - fnn_good_classes.h5
   - scaler_good_classes.pkl
   - label_encoders_good_classes.pkl
   \`\`\`
   
   If you don't have these files yet, the app will run in **demo mode** with simulated traffic.

3. **Install dependencies**
   \`\`\`bash
   pip install -r backend/requirements.txt
   \`\`\`

4. **Run the application**
   \`\`\`bash
   # Linux/Mac
   chmod +x run.sh
   ./run.sh
   
   # Windows
   python backend/app.py
   \`\`\`

5. **Access the dashboard**
   - Open your browser and navigate to: `http://localhost:5000`

## Using Your Trained Model

### Step 1: Prepare Your Model Files

Ensure your model files are in the correct format:
- **fnn_good_classes.h5** - Keras/TensorFlow model file
- **scaler_good_classes.pkl** - Fitted sklearn StandardScaler
- **label_encoders_good_classes.pkl** - Dictionary of LabelEncoders for categorical features

### Step 2: Place Files in Backend

\`\`\`bash
backend/models/
├── fnn_good_classes.h5
├── scaler_good_classes.pkl
└── label_encoders_good_classes.pkl
\`\`\`

### Step 3: Verify Feature Order

Update the `preprocess_traffic()` function in `app.py` to match your model's expected feature order:

\`\`\`python
features = np.array([[
    traffic_dict.get('feature_1', 0),
    traffic_dict.get('feature_2', 0),
    # ... add all your model's expected features
]])
\`\`\`

### Step 4: Update Feature Extraction

If using real network packets, implement actual feature extraction in the traffic simulation function.

## Using Real Network Traffic

Replace the `simulate_traffic()` function with actual packet sniffing:

\`\`\`python
# Example using scapy
from scapy.all import sniff

def capture_real_traffic():
    def packet_callback(packet):
        # Extract features from real packet
        traffic_packet = {
            'src_ip': packet[IP].src,
            'dst_ip': packet[IP].dst,
            'protocol': packet[IP].proto,
            # ... extract other features
        }
        # Process through model...
    
    sniff(prn=packet_callback, store=False)
\`\`\`

## API Endpoints

### REST API

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/` | GET | Main dashboard page |
| `/api/stats` | GET | Current statistics |
| `/api/traffic-history` | GET | Historical traffic (default: 100 latest) |
| `/api/alerts` | GET | Recent alerts (default: 50 latest) |

Query parameters:
- `limit` - Number of records to return (default: 100)

Example:
\`\`\`bash
curl http://localhost:5000/api/traffic-history?limit=200
\`\`\`

### WebSocket Events

**Client → Server:**
- `request_update` - Request current statistics

**Server → Client:**
- `response` - Connection confirmation
- `stats_update` - Updated class counters
- `traffic_update` - New traffic prediction

## Database Schema

### traffic_logs Table
\`\`\`sql
CREATE TABLE traffic_logs (
    id INTEGER PRIMARY KEY,
    timestamp TEXT,
    src_ip TEXT,
    dst_ip TEXT,
    protocol TEXT,
    predicted_label TEXT,
    confidence REAL,
    is_malicious INTEGER
);
\`\`\`

### alerts Table
\`\`\`sql
CREATE TABLE alerts (
    id INTEGER PRIMARY KEY,
    timestamp TEXT,
    alert_type TEXT,
    message TEXT,
    traffic_id INTEGER
);
\`\`\`

## Docker Deployment

### Build the image
\`\`\`bash
docker build -t ids-monitor .
\`\`\`

### Run the container
\`\`\`bash
docker run -p 5000:5000 \
  -v $(pwd)/backend/models:/app/backend/models \
  ids-monitor
\`\`\`

### Access dashboard
Open browser: `http://localhost:5000`

## Advanced Configuration

### Change Detection Threshold

Edit `app.py` in the alert creation logic:

\`\`\`python
if is_malicious and confidence > 0.8:  # Adjust confidence threshold
    # Create alert...
\`\`\`

### Modify Traffic Simulation Rate

In the `simulate_traffic()` function:

\`\`\`python
threading.Event().wait(2)  # Change 2 to desired seconds
\`\`\`

### Custom Alert Actions

Extend the `log_traffic_to_db()` function to send alerts to:
- Email notifications
- Slack/Discord webhooks
- SIEM systems
- Custom alerting services

## Troubleshooting

### Model not loading?
- Verify file paths in `backend/models/`
- Check TensorFlow version compatibility
- The app will automatically switch to demo mode

### WebSocket connection issues?
- Check firewall settings
- Verify Flask-SocketIO installation
- Check browser console for errors

### Port already in use?
\`\`\`bash
# Linux/Mac
lsof -i :5000
kill -9 <PID>

# Windows
netstat -ano | findstr :5000
taskkill /PID <PID> /F
\`\`\`

## Performance Notes

- Dashboard updates every 2 seconds by default
- Database stores unlimited traffic (implement cleanup for production)
- Limit live table to 1000 records (configurable)
- WebSocket broadcasts to all connected clients

## License

MIT License - Feel free to use and modify

## Support

For issues or questions, refer to the documentation or create an issue in the repository.
