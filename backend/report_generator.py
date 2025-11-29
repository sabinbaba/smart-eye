from datetime import datetime, timedelta
import json
import logging
from data_analyzer import DataAnalyzer

logger = logging.getLogger(__name__)

class ReportGenerator:
    """Generate analysis reports"""
    
    def __init__(self, db_path):
        self.analyzer = DataAnalyzer(db_path)
    
    def generate_daily_report(self) -> Dict:
        """Generate daily security report"""
        try:
            report = {
                'generated_at': datetime.now().isoformat(),
                'report_period': 'last_24_hours',
                'summary': self.analyzer.get_detection_accuracy_metrics(),
                'attack_timeline': self.analyzer.get_attack_timeline(24),
                'top_source_ips': self.analyzer.top_source_ips(20, 24),
                'top_dest_ips': self.analyzer.get_top_destination_ips(20, 24),
                'protocol_dist': self.analyzer.get_protocol_distribution(24),
                'hourly_stats': self.analyzer.get_traffic_stats_by_hour(24)
            }
            return report
        except Exception as e:
            logger.error(f"Error generating daily report: {e}")
            return {}
    
    def generate_weekly_report(self) -> Dict:
        """Generate weekly security report"""
        try:
            report = {
                'generated_at': datetime.now().isoformat(),
                'report_period': 'last_7_days',
                'summary': self.analyzer.get_detection_accuracy_metrics(),
                'attack_timeline': self.analyzer.get_attack_timeline(168),  # 7 days
                'top_source_ips': self.analyzer.get_top_source_ips(30, 168),
                'top_dest_ips': self.analyzer.get_top_destination_ips(30, 168),
                'protocol_dist': self.analyzer.get_protocol_distribution(168),
            }
            return report
        except Exception as e:
            logger.error(f"Error generating weekly report: {e}")
            return {}
    
    def save_report(self, report, filename):
        """Save report to file"""
        try:
            with open(filename, 'w') as f:
                json.dump(report, f, indent=2)
            logger.info(f"Report saved to {filename}")
            return True
        except Exception as e:
            logger.error(f"Error saving report: {e}")
            return False
