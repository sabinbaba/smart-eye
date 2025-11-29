#!/bin/bash

# Install Python dependencies
pip install -r backend/requirements.txt

# Create necessary directories
mkdir -p backend/models
mkdir -p frontend/static/js
mkdir -p frontend/static/css
mkdir -p frontend/templates

# Run the Flask application
cd backend
python app.py
