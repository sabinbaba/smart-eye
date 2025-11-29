import os

class Config:
    """Application configuration"""
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'dev-secret-key-change-in-production'
    SOCKETIO_CORS_ALLOWED_ORIGINS = ["*"]
    DATABASE_URL = os.environ.get('DATABASE_URL') or 'sqlite:///backend/ids_traffic.db'
    
    # Model settings
    MODEL_PATH = os.environ.get('MODEL_PATH') or 'backend/models/fnn_good_classes.h5'
    SCALER_PATH = os.environ.get('SCALER_PATH') or 'backend/models/scaler_good_classes.pkl'
    ENCODERS_PATH = os.environ.get('ENCODERS_PATH') or 'backend/models/label_encoders_good_classes.pkl'
    
    # Traffic settings
    TRAFFIC_CLASSES = ['BENIGN', 'DDoS', 'DoS Hulk', 'PortScan']
    CONFIDENCE_THRESHOLD = 0.8  # Alert threshold
    TRAFFIC_BUFFER_SIZE = 1000
    SIMULATION_INTERVAL = 2  # seconds
    
    # Logging
    LOG_LEVEL = os.environ.get('LOG_LEVEL') or 'INFO'
