#!/bin/bash

# Production deployment script using Gunicorn

# Activate virtual environment
source venv/bin/activate

# Install production server
pip install gunicorn

# Run with Gunicorn (4 workers, 2 threads each)
gunicorn \
  --workers=4 \
  --threads=2 \
  --worker-class=gthread \
  --bind=0.0.0.0:5000 \
  --timeout=120 \
  --access-logfile=- \
  --error-logfile=- \
  backend.app_enhanced:app

# For async workers with gevent (if using --worker-class gevent):
# gunicorn \
#   --workers=4 \
#   --worker-class=gevent \
#   --worker-connections=1000 \
#   --bind=0.0.0.0:5000 \
#   backend.app_enhanced:app
