import sqlite3
import pandas as pd
from datetime import datetime, timedelta
import logging
from typing import List, Dict, Tuple

logger = logging.getLogger(__name__)

class DataAnalyzer:
    """Analyze historical traffic data"""
    
    def __init__(self, db_path):
        self.db_path = db_path
    
    def get_traffic_stats_by_hour(self, hours=24) -> List[Dict]:
        """Get traffic statistics grouped by hour"""
        try:
            conn = sqlite3.connect(self.db_path)
            query = f"""
                SELECT 
                    strftime('%Y-%m-%d %H:00:00', timestamp) as hour,
                    predicted_label,
                    COUNT(*) as count,
                    AVG(confidence) as avg_confidence
                FROM traffic_logs
                WHERE datetime(timestamp) >= datetime('now', '-{hours} hours')
                GROUP BY hour, predicted_label
                ORDER BY hour DESC
            """
            df = pd.read_sql_query(query, conn)
            conn.close()
            return df.to_dict('records')
        except Exception as e:
            logger.error(f"Error getting hourly stats: {e}")
            return []
    
    def get_top_source_ips(self, limit=20, time_range_hours=24) -> List[Dict]:
        """Get top source IPs by traffic volume"""
        try:
            conn = sqlite3.connect(self.db_path)
            query = f"""
                SELECT 
                    src_ip,
                    COUNT(*) as packet_count,
                    SUM(CASE WHEN is_malicious=1 THEN 1 ELSE 0 END) as malicious_count,
                    AVG(confidence) as avg_confidence
                FROM traffic_logs
                WHERE datetime(timestamp) >= datetime('now', '-{time_range_hours} hours')
                GROUP BY src_ip
                ORDER BY packet_count DESC
                LIMIT ?
            """
            df = pd.read_sql_query(query, conn, params=[limit])
            conn.close()
            return df.to_dict('records')
        except Exception as e:
            logger.error(f"Error getting top source IPs: {e}")
            return []
    
    def get_top_destination_ips(self, limit=20, time_range_hours=24) -> List[Dict]:
        """Get top destination IPs"""
        try:
            conn = sqlite3.connect(self.db_path)
            query = f"""
                SELECT 
                    dst_ip,
                    COUNT(*) as packet_count,
                    SUM(CASE WHEN is_malicious=1 THEN 1 ELSE 0 END) as malicious_count
                FROM traffic_logs
                WHERE datetime(timestamp) >= datetime('now', '-{time_range_hours} hours')
                GROUP BY dst_ip
                ORDER BY packet_count DESC
                LIMIT ?
            """
            df = pd.read_sql_query(query, conn, params=[limit])
            conn.close()
            return df.to_dict('records')
        except Exception as e:
            logger.error(f"Error getting top dest IPs: {e}")
            return []
    
    def get_attack_timeline(self, time_range_hours=24) -> List[Dict]:
        """Get timeline of attacks"""
        try:
            conn = sqlite3.connect(self.db_path)
            query = f"""
                SELECT 
                    datetime(timestamp) as time,
                    predicted_label as attack_type,
                    src_ip,
                    dst_ip,
                    confidence
                FROM traffic_logs
                WHERE is_malicious=1 
                AND datetime(timestamp) >= datetime('now', '-{time_range_hours} hours')
                ORDER BY timestamp DESC
            """
            df = pd.read_sql_query(query, conn)
            conn.close()
            return df.to_dict('records')
        except Exception as e:
            logger.error(f"Error getting attack timeline: {e}")
            return []
    
    def get_protocol_distribution(self, time_range_hours=24) -> List[Dict]:
        """Get protocol distribution"""
        try:
            conn = sqlite3.connect(self.db_path)
            query = f"""
                SELECT 
                    protocol,
                    COUNT(*) as count,
                    SUM(CASE WHEN is_malicious=1 THEN 1 ELSE 0 END) as malicious_count
                FROM traffic_logs
                WHERE datetime(timestamp) >= datetime('now', '-{time_range_hours} hours')
                GROUP BY protocol
                ORDER BY count DESC
            """
            df = pd.read_sql_query(query, conn)
            conn.close()
            return df.to_dict('records')
        except Exception as e:
            logger.error(f"Error getting protocol distribution: {e}")
            return []
    
    def export_to_csv(self, output_file, time_range_hours=24) -> bool:
        """Export traffic logs to CSV"""
        try:
            conn = sqlite3.connect(self.db_path)
            query = f"""
                SELECT *
                FROM traffic_logs
                WHERE datetime(timestamp) >= datetime('now', '-{time_range_hours} hours')
                ORDER BY timestamp DESC
            """
            df = pd.read_sql_query(query, conn)
            df.to_csv(output_file, index=False)
            conn.close()
            logger.info(f"Exported {len(df)} records to {output_file}")
            return True
        except Exception as e:
            logger.error(f"Error exporting to CSV: {e}")
            return False
    
    def get_detection_accuracy_metrics(self) -> Dict:
        """Get detection metrics"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Total traffic
            cursor.execute("SELECT COUNT(*) FROM traffic_logs")
            total = cursor.fetchone()[0]
            
            # Malicious detected
            cursor.execute("SELECT COUNT(*) FROM traffic_logs WHERE is_malicious=1")
            malicious = cursor.fetchone()[0]
            
            # High confidence predictions
            cursor.execute("SELECT COUNT(*) FROM traffic_logs WHERE confidence > 0.9")
            high_conf = cursor.fetchone()[0]
            
            conn.close()
            
            return {
                'total_packets': total,
                'malicious_detected': malicious,
                'benign_traffic': total - malicious,
                'high_confidence_predictions': high_conf,
                'detection_rate': (malicious / total * 100) if total > 0 else 0,
                'false_alarm_rate': ((total - malicious) / total * 100) if total > 0 else 0
            }
        except Exception as e:
            logger.error(f"Error calculating metrics: {e}")
            return {}
