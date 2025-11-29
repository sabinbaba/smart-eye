import logging
import smtplib
import json
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
from typing import List, Dict, Callable
import requests

logger = logging.getLogger(__name__)

class AlertManager:
    """Manages various alert and notification channels"""
    
    def __init__(self, db):
        self.db = db
        self.handlers = {}
        self.alert_history = []
        self.max_history = 1000
    
    def register_handler(self, name: str, handler: Callable):
        """Register a notification handler"""
        self.handlers[name] = handler
        logger.info(f"Registered alert handler: {name}")
    
    def trigger_alert(self, alert_type: str, message: str, severity: str = 'medium', 
                     traffic_data: Dict = None, **kwargs):
        """Trigger an alert through all registered handlers"""
        alert = {
            'id': len(self.alert_history),
            'timestamp': datetime.now().isoformat(),
            'type': alert_type,
            'message': message,
            'severity': severity,
            'traffic_data': traffic_data,
            'additional_data': kwargs
        }
        
        # Store in history
        self.alert_history.append(alert)
        if len(self.alert_history) > self.max_history:
            self.alert_history.pop(0)
        
        # Log to database
        self.db.create_alert(
            alert['timestamp'],
            alert_type,
            message,
            severity=severity
        )
        
        # Trigger all handlers
        for name, handler in self.handlers.items():
            try:
                handler(alert)
            except Exception as e:
                logger.error(f"Error in handler {name}: {e}")
    
    def get_history(self, limit=100) -> List[Dict]:
        """Get alert history"""
        return self.alert_history[-limit:]

class EmailNotifier:
    """Send email alerts"""
    
    def __init__(self, smtp_server: str, smtp_port: int, sender_email: str, 
                 sender_password: str, recipient_emails: List[str]):
        self.smtp_server = smtp_server
        self.smtp_port = smtp_port
        self.sender_email = sender_email
        self.sender_password = sender_password
        self.recipient_emails = recipient_emails
    
    def send_alert(self, alert: Dict):
        """Send email alert"""
        try:
            message = MIMEMultipart()
            message['From'] = self.sender_email
            message['To'] = ', '.join(self.recipient_emails)
            
            severity_emoji = {
                'high': '🔴',
                'medium': '🟡',
                'low': '🟢'
            }
            
            message['Subject'] = f"{severity_emoji.get(alert['severity'], '⚠️')} IDS Alert: {alert['type']}"
            
            # Email body
            body = f"""
            <html>
                <body style="font-family: Arial, sans-serif;">
                    <h2 style="color: #d9534f;">Security Alert</h2>
                    <p><strong>Type:</strong> {alert['type']}</p>
                    <p><strong>Severity:</strong> <span style="color: red;">{alert['severity'].upper()}</span></p>
                    <p><strong>Time:</strong> {alert['timestamp']}</p>
                    <p><strong>Message:</strong> {alert['message']}</p>
                    
                    {self._format_traffic_data(alert.get('traffic_data', {}))}
                    
                    <hr>
                    <p style="font-size: 12px; color: #666;">
                        IDS Monitoring System - Automated Alert
                    </p>
                </body>
            </html>
            """
            
            message.attach(MIMEText(body, 'html'))
            
            # Send email
            with smtplib.SMTP_SSL(self.smtp_server, self.smtp_port) as server:
                server.login(self.sender_email, self.sender_password)
                server.send_message(message)
            
            logger.info(f"Email alert sent for {alert['type']}")
        except Exception as e:
            logger.error(f"Error sending email alert: {e}")
    
    def _format_traffic_data(self, data: Dict) -> str:
        """Format traffic data for email"""
        if not data:
            return ""
        
        return f"""
            <h3>Traffic Details:</h3>
            <ul>
                <li><strong>Source IP:</strong> {data.get('src_ip', 'N/A')}</li>
                <li><strong>Dest IP:</strong> {data.get('dst_ip', 'N/A')}</li>
                <li><strong>Protocol:</strong> {data.get('protocol', 'N/A')}</li>
                <li><strong>Confidence:</strong> {data.get('confidence', 0) * 100:.1f}%</li>
            </ul>
        """

class SlackNotifier:
    """Send Slack notifications"""
    
    def __init__(self, webhook_url: str):
        self.webhook_url = webhook_url
    
    def send_alert(self, alert: Dict):
        """Send Slack alert"""
        try:
            color_map = {
                'high': '#d9534f',    # Red
                'medium': '#f0ad4e',  # Orange
                'low': '#5cb85c'      # Green
            }
            
            payload = {
                'attachments': [{
                    'color': color_map.get(alert['severity'], '#337ab7'),
                    'title': f"IDS Alert: {alert['type']}",
                    'text': alert['message'],
                    'fields': [
                        {'title': 'Severity', 'value': alert['severity'].upper(), 'short': True},
                        {'title': 'Time', 'value': alert['timestamp'], 'short': True},
                    ],
                    'footer': 'IDS Monitoring System',
                    'ts': int(datetime.fromisoformat(alert['timestamp']).timestamp())
                }]
            }
            
            # Add traffic data if present
            if alert.get('traffic_data'):
                traffic = alert['traffic_data']
                payload['attachments'][0]['fields'].extend([
                    {'title': 'Source IP', 'value': traffic.get('src_ip', 'N/A'), 'short': True},
                    {'title': 'Dest IP', 'value': traffic.get('dst_ip', 'N/A'), 'short': True},
                    {'title': 'Protocol', 'value': traffic.get('protocol', 'N/A'), 'short': True},
                    {'title': 'Confidence', 'value': f"{traffic.get('confidence', 0) * 100:.1f}%", 'short': True},
                ])
            
            response = requests.post(self.webhook_url, json=payload)
            response.raise_for_status()
            logger.info(f"Slack alert sent for {alert['type']}")
        except Exception as e:
            logger.error(f"Error sending Slack alert: {e}")

class WebhookNotifier:
    """Send webhooks to custom endpoints"""
    
    def __init__(self, webhook_url: str):
        self.webhook_url = webhook_url
    
    def send_alert(self, alert: Dict):
        """Send webhook alert"""
        try:
            response = requests.post(
                self.webhook_url,
                json=alert,
                timeout=10,
                headers={'Content-Type': 'application/json'}
            )
            response.raise_for_status()
            logger.info(f"Webhook alert sent to {self.webhook_url}")
        except Exception as e:
            logger.error(f"Error sending webhook alert: {e}")

class AlertRuleEngine:
    """Rule-based alert generation"""
    
    def __init__(self, db):
        self.db = db
        self.rules = {}
    
    def add_rule(self, rule_name: str, condition_func: Callable, severity: str = 'medium'):
        """Add an alert rule"""
        self.rules[rule_name] = {
            'condition': condition_func,
            'severity': severity
        }
        logger.info(f"Added alert rule: {rule_name}")
    
    def evaluate_traffic(self, traffic: Dict) -> List[Dict]:
        """Evaluate traffic against all rules"""
        triggered_alerts = []
        
        for rule_name, rule in self.rules.items():
            try:
                if rule['condition'](traffic):
                    triggered_alerts.append({
                        'rule': rule_name,
                        'severity': rule['severity'],
                        'traffic': traffic
                    })
            except Exception as e:
                logger.error(f"Error evaluating rule {rule_name}: {e}")
        
        return triggered_alerts

class AnomalyDetector:
    """Detect anomalous traffic patterns"""
    
    def __init__(self, baseline_window=1000):
        self.baseline_window = baseline_window
        self.traffic_history = []
        self.baseline_stats = {}
    
    def update_baseline(self, traffic: Dict):
        """Update baseline statistics"""
        self.traffic_history.append(traffic)
        
        if len(self.traffic_history) > self.baseline_window:
            self.traffic_history.pop(0)
        
        # Recalculate baseline
        self._calculate_baseline()
    
    def _calculate_baseline(self):
        """Calculate baseline statistics"""
        if not self.traffic_history:
            return
        
        # Calculate average confidence and other metrics
        import numpy as np
        confidences = [t.get('confidence', 0) for t in self.traffic_history]
        
        self.baseline_stats = {
            'avg_confidence': np.mean(confidences) if confidences else 0.5,
            'std_confidence': np.std(confidences) if confidences else 0.2,
            'total_traffic': len(self.traffic_history)
        }
    
    def detect_anomaly(self, traffic: Dict, threshold=2.0) -> bool:
        """Detect if traffic is anomalous"""
        if not self.baseline_stats:
            return False
        
        confidence = traffic.get('confidence', 0)
        avg = self.baseline_stats['avg_confidence']
        std = self.baseline_stats['std_confidence']
        
        # Check if confidence is outlier (Z-score > threshold)
        if std > 0:
            z_score = abs((confidence - avg) / std)
            return z_score > threshold
        
        return False
