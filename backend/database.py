import sqlite3
from datetime import datetime
import logging

logger = logging.getLogger(__name__)

class Database:
    """Database manager for traffic logging and alerts"""
    
    def __init__(self, db_path):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize SQLite database"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Traffic logs table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS traffic_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    src_ip TEXT,
                    dst_ip TEXT,
                    protocol TEXT,
                    predicted_label TEXT NOT NULL,
                    confidence REAL,
                    is_malicious INTEGER,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            # Alerts table
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS alerts (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TEXT NOT NULL,
                    alert_type TEXT NOT NULL,
                    message TEXT,
                    traffic_id INTEGER,
                    severity TEXT DEFAULT 'medium',
                    acknowledged INTEGER DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY(traffic_id) REFERENCES traffic_logs(id)
                )
            ''')
            
            # Create indexes for better query performance
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_timestamp ON traffic_logs(timestamp)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_label ON traffic_logs(predicted_label)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_malicious ON traffic_logs(is_malicious)')
            cursor.execute('CREATE INDEX IF NOT EXISTS idx_alert_type ON alerts(alert_type)')
            
            conn.commit()
            conn.close()
            logger.info(f"Database initialized at {self.db_path}")
        except Exception as e:
            logger.error(f"Error initializing database: {e}")
    
    def log_traffic(self, timestamp, src_ip, dst_ip, protocol, predicted_label, confidence):
        """Log traffic prediction to database"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            is_malicious = 0 if predicted_label == 'BENIGN' else 1
            
            cursor.execute('''
                INSERT INTO traffic_logs 
                (timestamp, src_ip, dst_ip, protocol, predicted_label, confidence, is_malicious)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (timestamp, src_ip, dst_ip, protocol, predicted_label, confidence, is_malicious))
            
            traffic_id = cursor.lastrowid
            conn.commit()
            conn.close()
            return traffic_id
        except Exception as e:
            logger.error(f"Error logging traffic: {e}")
            return None
    
    def create_alert(self, timestamp, alert_type, message, traffic_id=None, severity='medium'):
        """Create an alert"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO alerts (timestamp, alert_type, message, traffic_id, severity)
                VALUES (?, ?, ?, ?, ?)
            ''', (timestamp, alert_type, message, traffic_id, severity))
            
            conn.commit()
            conn.close()
        except Exception as e:
            logger.error(f"Error creating alert: {e}")
    
    def get_traffic_history(self, limit=100, offset=0):
        """Get traffic history"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT id, timestamp, src_ip, dst_ip, protocol, predicted_label, confidence
                FROM traffic_logs
                ORDER BY id DESC
                LIMIT ? OFFSET ?
            ''', (limit, offset))
            
            columns = [description[0] for description in cursor.description]
            traffic_list = [dict(zip(columns, row)) for row in cursor.fetchall()]
            conn.close()
            
            return traffic_list
        except Exception as e:
            logger.error(f"Error fetching traffic history: {e}")
            return []
    
    def get_alerts(self, limit=50, offset=0):
        """Get alerts"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT id, timestamp, alert_type, message, severity, acknowledged
                FROM alerts
                ORDER BY id DESC
                LIMIT ? OFFSET ?
            ''', (limit, offset))
            
            columns = [description[0] for description in cursor.description]
            alerts = [dict(zip(columns, row)) for row in cursor.fetchall()]
            conn.close()
            
            return alerts
        except Exception as e:
            logger.error(f"Error fetching alerts: {e}")
            return []
    
    def get_statistics(self, time_range_seconds=3600):
        """Get traffic statistics"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Count by class
            cursor.execute('''
                SELECT predicted_label, COUNT(*) as count
                FROM traffic_logs
                WHERE datetime(timestamp) >= datetime('now', ? || ' seconds')
                GROUP BY predicted_label
            ''', (-time_range_seconds,))
            
            columns = [description[0] for description in cursor.description]
            stats = [dict(zip(columns, row)) for row in cursor.fetchall()]
            conn.close()
            
            return stats
        except Exception as e:
            logger.error(f"Error fetching statistics: {e}")
            return []
    
    def cleanup_old_data(self, days=30):
        """Delete old traffic logs and alerts"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                DELETE FROM traffic_logs
                WHERE datetime(created_at) < datetime('now', ? || ' days')
            ''', (-days,))
            
            cursor.execute('''
                DELETE FROM alerts
                WHERE datetime(created_at) < datetime('now', ? || ' days')
            ''', (-days,))
            
            conn.commit()
            conn.close()
            logger.info(f"Cleaned up data older than {days} days")
        except Exception as e:
            logger.error(f"Error cleaning up data: {e}")
