# IDS Monitoring Dashboard - Quick Start Guide

## Installation & Setup Guide

There are **3 ways** to run this application:

1. **Local Development** (Linux/Mac/Windows)
2. **Docker** (recommended for easy deployment)
3. **Production with Docker Compose**

---

## Method 1: Local Development Setup

### Prerequisites
- **Python 3.9 or higher** - [Download here](https://www.python.org/)
- **pip** - Usually comes with Python
- **Git** (optional, for cloning)

### Step-by-Step Installation

#### 1. Navigate to your project directory
\`\`\`bash
cd ids-monitoring-dashboard
\`\`\`

#### 2. Create a Python virtual environment
\`\`\`bash
# Linux/Mac
python3 -m venv venv
source venv/bin/activate

# Windows
python -m venv venv
venv\Scripts\activate
\`\`\`

#### 3. Upgrade pip
\`\`\`bash
pip install --upgrade pip
\`\`\`

#### 4. Install dependencies
\`\`\`bash
pip install -r backend/requirements.txt
\`\`\`

#### 5. Create necessary directories
\`\`\`bash
mkdir -p backend/models
mkdir -p data
\`\`\`

#### 6. Add your ML model files
Copy these files to `backend/models/`:
- `fnn_good_classes.h5`
- `scaler_good_classes.pkl`
- `label_encoders_good_classes.pkl`

\`\`\`bash
# Example:
cp /path/to/fnn_good_classes.h5 backend/models/
cp /path/to/scaler_good_classes.pkl backend/models/
cp /path/to/label_encoders_good_classes.pkl backend/models/
\`\`\`

#### 7. Run the application
\`\`\`bash
# Linux/Mac
python backend/app_enhanced.py --mode=advanced

# Windows
python backend/app_enhanced.py --mode=advanced
\`\`\`

#### 8. Open in browser
Navigate to: **http://localhost:5000**

### Running in Different Modes

\`\`\`bash
# Demo mode (simulated traffic, no model needed)
python backend/app_enhanced.py --mode=demo

# Advanced mode (realistic attack patterns with your model)
python backend/app_enhanced.py --mode=advanced

# Real packet capture (requires sudo/admin)
sudo python backend/app_enhanced.py --mode=real --interface=eth0

# PCAP file replay
python backend/app_enhanced.py --mode=replay --pcap-file=traffic.pcap
\`\`\`

### Stopping the application
Press `Ctrl+C` in the terminal

---

## Method 2: Docker (Single Container)

### Prerequisites
- **Docker** installed - [Download here](https://www.docker.com/)
- Your ML model files in `backend/models/`

### Quick Docker Setup

#### 1. Build the Docker image
\`\`\`bash
docker build -f Dockerfile-advanced -t ids-monitor:latest .
\`\`\`

#### 2. Run the container
\`\`\`bash
docker run -p 5000:5000 \
  -v $(pwd)/backend/models:/app/backend/models \
  -v ids_db:/app/backend \
  --name ids-monitor \
  ids-monitor:latest
\`\`\`

**On Windows (PowerShell):**
\`\`\`powershell
docker run -p 5000:5000 `
  -v ${PWD}/backend/models:/app/backend/models `
  -v ids_db:/app/backend `
  --name ids-monitor `
  ids-monitor:latest
\`\`\`

#### 3. Access the dashboard
Open: **http://localhost:5000**

#### 4. View logs
\`\`\`bash
docker logs -f ids-monitor
\`\`\`

#### 5. Stop the container
\`\`\`bash
docker stop ids-monitor
docker rm ids-monitor
\`\`\`

---

## Method 3: Docker Compose (Recommended for Production)

### Prerequisites
- **Docker** and **Docker Compose** installed
- Your ML model files in `backend/models/`

### Quick Docker Compose Setup

#### 1. Start the application
\`\`\`bash
docker-compose up -d
\`\`\`

This starts:
- IDS Monitor application (port 5000)
- Optional PostgreSQL database (for production)

#### 2. Check status
\`\`\`bash
docker-compose ps
\`\`\`

#### 3. View logs
\`\`\`bash
docker-compose logs -f ids-monitor
\`\`\`

#### 4. Access the dashboard
Open: **http://localhost:5000**

#### 5. Stop everything
\`\`\`bash
docker-compose down
\`\`\`

#### 6. To keep data after stopping
The database is stored in Docker volumes, so your data persists.

---

## Common Installation Issues

### Issue: "Module not found" error

**Solution:**
\`\`\`bash
# Make sure you activated the virtual environment
source venv/bin/activate  # Linux/Mac
venv\Scripts\activate     # Windows

# Then reinstall dependencies
pip install -r backend/requirements.txt
\`\`\`

### Issue: Port 5000 already in use

**Linux/Mac:**
\`\`\`bash
# Find and kill the process
lsof -i :5000
kill -9 <PID>
\`\`\`

**Windows:**
\`\`\`bash
netstat -ano | findstr :5000
taskkill /PID <PID> /F
\`\`\`

### Issue: Model files not loading

**Solution:**
1. Check files exist in `backend/models/`
2. Verify file permissions
3. Check console for error messages
4. The app will run in demo mode if models don't load

### Issue: Docker image build fails

**Solution:**
\`\`\`bash
# Clear Docker cache and rebuild
docker build --no-cache -f Dockerfile-advanced -t ids-monitor:latest .
\`\`\`

---

## Verification Checklist

After installation, verify everything works:

- [ ] Application starts without errors
- [ ] Dashboard opens at http://localhost:5000
- [ ] Live traffic table shows data
- [ ] Charts and stats update automatically
- [ ] WebSocket connection shows "Connected" in browser console
- [ ] Model predictions show predicted labels

---

## Next Steps

1. **Configure Alerts** - Set up email/Slack notifications (see DEPLOYMENT.md)
2. **Add Real Traffic** - Replace simulation with real packet capture
3. **View Analytics** - Navigate to `/analytics` for detailed statistics
4. **Deploy to Production** - Follow DEPLOYMENT.md for production setup
5. **Setup Monitoring** - Configure system monitoring and backups

---

## File Locations

After installation, you should have:

\`\`\`
ids-monitoring-dashboard/
├── backend/
│   ├── models/
│   │   ├── fnn_good_classes.h5           ✓ Copy here
│   │   ├── scaler_good_classes.pkl       ✓ Copy here
│   │   └── label_encoders_good_classes.pkl ✓ Copy here
│   ├── ids_traffic.db                    (created automatically)
│   └── app_enhanced.py
├── frontend/
│   └── templates/
│       └── index.html
├── data/                                 (created automatically)
├── venv/                                 (created by installation)
├── docker-compose.yml
└── Dockerfile-advanced
\`\`\`

---

## Support

For detailed documentation, see:
- **DEPLOYMENT.md** - Production deployment
- **API-DOCUMENTATION.md** - API reference
- **README.md** - Project overview
