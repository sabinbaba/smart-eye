# Docker Installation & Usage Guide

Complete guide to running the IDS Monitoring Dashboard with Docker.

## What is Docker?

Docker is a containerization platform that packages your application with all dependencies in an isolated environment. This means:
- No installation headaches
- Works on any system (Windows, Mac, Linux)
- Consistent environment everywhere
- Easy to scale

## Installation Prerequisites

### Docker Installation

**Windows & Mac:**
1. Download [Docker Desktop](https://www.docker.com/products/docker-desktop)
2. Install and launch
3. Sign up for free Docker account (optional)

**Linux (Ubuntu/Debian):**
\`\`\`bash
sudo apt-get update
sudo apt-get install docker.io docker-compose
sudo usermod -aG docker $USER
newgrp docker
\`\`\`

### Verify Installation
\`\`\`bash
docker --version
docker-compose --version
\`\`\`

---

## Option A: Docker Single Container

Use this for quick testing or simple deployments.

### Step 1: Prepare Model Files

Create `backend/models/` directory and add:
\`\`\`
backend/models/
├── fnn_good_classes.h5
├── scaler_good_classes.pkl
└── label_encoders_good_classes.pkl
\`\`\`

### Step 2: Build Image

\`\`\`bash
docker build -f Dockerfile-advanced -t ids-monitor:latest .
\`\`\`

**What this does:**
- Creates a Docker image named `ids-monitor:latest`
- Installs Python and all dependencies
- Sets up the Flask application

**Monitor build progress:**
\`\`\`bash
docker build -f Dockerfile-advanced -t ids-monitor:latest . 2>&1 | tee build.log
\`\`\`

### Step 3: Run Container

\`\`\`bash
docker run -p 5000:5000 \
  -v $(pwd)/backend/models:/app/backend/models \
  -v ids_db:/app/backend \
  --name ids-monitor \
  --restart unless-stopped \
  ids-monitor:latest
\`\`\`

**Parameter explanations:**
| Parameter | Meaning |
|-----------|---------|
| `-p 5000:5000` | Map port 5000 (host) → 5000 (container) |
| `-v $(pwd)/backend/models:/app/backend/models` | Mount local models folder |
| `-v ids_db:/app/backend` | Store database in Docker volume |
| `--name ids-monitor` | Container name for easy reference |
| `--restart unless-stopped` | Auto-restart if it crashes |

### Step 4: Monitor Container

\`\`\`bash
# View logs
docker logs -f ids-monitor

# Check container status
docker ps

# See resource usage
docker stats ids-monitor
\`\`\`

### Step 5: Access Dashboard

Open browser: **http://localhost:5000**

### Step 6: Stop Container

\`\`\`bash
docker stop ids-monitor
docker rm ids-monitor
\`\`\`

---

## Option B: Docker Compose (Recommended)

Use this for production with multiple services (app + database).

### Step 1: Prepare Files

Ensure you have:
\`\`\`
├── docker-compose.yml
├── Dockerfile-advanced
├── backend/
│   ├── models/
│   │   ├── fnn_good_classes.h5
│   │   ├── scaler_good_classes.pkl
│   │   └── label_encoders_good_classes.pkl
│   └── app_enhanced.py
└── frontend/
\`\`\`

### Step 2: Start Services

\`\`\`bash
# Start in background
docker-compose up -d

# Or start with logs visible (use Ctrl+C to stop)
docker-compose up
\`\`\`

### Step 3: Monitor Services

\`\`\`bash
# View running services
docker-compose ps

# View logs
docker-compose logs -f

# View logs for specific service
docker-compose logs -f ids-monitor
docker-compose logs -f postgres
\`\`\`

### Step 4: Access Services

- **Dashboard:** http://localhost:5000
- **API:** http://localhost:5000/api/stats
- **Database:** localhost:5432 (if using PostgreSQL)

### Step 5: Manage Services

\`\`\`bash
# Stop all services (keep data)
docker-compose stop

# Start stopped services
docker-compose start

# Restart a service
docker-compose restart ids-monitor

# View detailed info
docker-compose config

# Remove everything (WARNING: deletes data)
docker-compose down -v
\`\`\`

---

## Docker Compose with Database

For production deployments with PostgreSQL:

### Enable PostgreSQL

\`\`\`bash
# Start with database profile
docker-compose --profile with-db up -d
\`\`\`

### Update Configuration

Edit `backend/config.py`:
\`\`\`python
DATABASE_URL = "postgresql://ids_user:secure_password@postgres:5432/ids_monitoring"
\`\`\`

### Database Operations

\`\`\`bash
# Access database
docker exec -it ids-db psql -U ids_user -d ids_monitoring

# Backup database
docker exec ids-db pg_dump -U ids_user ids_monitoring > backup.sql

# Restore database
docker exec -i ids-db psql -U ids_user ids_monitoring < backup.sql
\`\`\`

---

## Useful Docker Commands

### Image Management

\`\`\`bash
# List all images
docker images

# Remove image
docker rmi ids-monitor:latest

# Tag image
docker tag ids-monitor:latest ids-monitor:v1.0

# Push to registry
docker push your-registry/ids-monitor:latest
\`\`\`

### Container Management

\`\`\`bash
# List running containers
docker ps

# List all containers (including stopped)
docker ps -a

# View container logs
docker logs ids-monitor

# Execute command inside container
docker exec -it ids-monitor bash

# Inspect container
docker inspect ids-monitor

# View container resource usage
docker stats ids-monitor

# Copy files from container
docker cp ids-monitor:/app/backend/ids_traffic.db ./backup/
\`\`\`

### Volume Management

\`\`\`bash
# List volumes
docker volume ls

# Inspect volume
docker volume inspect ids_db

# Clean up unused volumes
docker volume prune
\`\`\`

---

## Troubleshooting

### Container won't start

**Check logs:**
\`\`\`bash
docker logs ids-monitor
\`\`\`

**Common causes:**
- Port 5000 already in use
- Model files missing
- TensorFlow version incompatibility

**Solution:**
\`\`\`bash
# Kill process using port 5000
docker ps | grep 5000
docker stop <container-id>

# Rebuild image
docker build --no-cache -f Dockerfile-advanced -t ids-monitor:latest .
\`\`\`

### WebSocket connection fails

**In browser console:**
Check for connection errors

**Solution:**
\`\`\`bash
# Restart container
docker-compose restart ids-monitor

# Check firewall
sudo ufw allow 5000/tcp
\`\`\`

### Out of disk space

\`\`\`bash
# Clean up Docker
docker system prune -a

# Remove old images
docker image prune -a

# Clean up volumes
docker volume prune
\`\`\`

### Model not loading

\`\`\`bash
# Verify files in container
docker exec ids-monitor ls -la /app/backend/models/

# Check file permissions
docker exec ids-monitor chmod 644 /app/backend/models/*

# Restart container
docker-compose restart ids-monitor
\`\`\`

### High memory usage

**Reduce in docker-compose.yml:**
\`\`\`yaml
services:
  ids-monitor:
    deploy:
      resources:
        limits:
          cpus: '1'
          memory: 512M
\`\`\`

---

## Production Deployment

### Health Checks

Docker Compose includes health checks:
\`\`\`yaml
healthcheck:
  test: ["CMD", "curl", "-f", "http://localhost:5000"]
  interval: 30s
  timeout: 10s
  retries: 3
  start_period: 40s
\`\`\`

### Auto-Restart

\`\`\`bash
# Already configured in docker-compose.yml
restart: unless-stopped
\`\`\`

### Backup Strategy

\`\`\`bash
# Automated daily backup
docker exec ids-monitor cp /app/backend/ids_traffic.db /app/backup/ids_traffic_$(date +%Y%m%d).db
\`\`\`

### Scaling with Multiple Containers

\`\`\`bash
# Scale to 3 instances (load balancing required)
docker-compose up -d --scale ids-monitor=3
\`\`\`

---

## Docker Networking

### Connect to External Services

\`\`\`yaml
networks:
  ids-network:
    driver: bridge
\`\`\`

### Container Communication

\`\`\`bash
# From another container, use service name
curl http://ids-monitor:5000/api/stats
\`\`\`

---

## Security Best Practices

1. **Use secrets for sensitive data:**
\`\`\`bash
echo "your-secure-key" | docker secret create app-secret -
\`\`\`

2. **Run as non-root user:**
\`\`\`dockerfile
USER appuser
\`\`\`

3. **Limit resource usage:**
\`\`\`yaml
resources:
  limits:
    cpus: '1'
    memory: 512M
\`\`\`

4. **Use read-only file system:**
\`\`\`bash
docker run --read-only ...
\`\`\`

---

## Quick Reference Cheat Sheet

\`\`\`bash
# Build
docker build -f Dockerfile-advanced -t ids-monitor:latest .

# Run single container
docker run -p 5000:5000 -v $(pwd)/backend/models:/app/backend/models ids-monitor:latest

# Compose - start
docker-compose up -d

# Compose - logs
docker-compose logs -f

# Compose - stop
docker-compose down

# Check status
docker ps

# View logs
docker logs -f ids-monitor

# Stop container
docker stop ids-monitor

# Cleanup
docker system prune -a
\`\`\`

---

## Additional Resources

- [Docker Official Docs](https://docs.docker.com/)
- [Docker Compose Docs](https://docs.docker.com/compose/)
- [Best Practices](https://docs.docker.com/develop/dev-best-practices/)

For detailed deployment, see **DEPLOYMENT.md**
