from flask import Blueprint, jsonify, request
from alert_manager import AlertManager

alerts_bp = Blueprint('alerts', __name__, url_prefix='/api/alerts')

# Store alert manager instance (injected by main app)
alert_manager = None

@alerts_bp.route('/history')
def get_alert_history():
    """Get alert history"""
    limit = request.args.get('limit', 100, type=int)
    return jsonify(alert_manager.get_history(limit))

@alerts_bp.route('/trigger', methods=['POST'])
def trigger_alert():
    """Manually trigger an alert (for testing)"""
    data = request.json
    alert_manager.trigger_alert(
        alert_type=data.get('type', 'Manual Alert'),
        message=data.get('message', 'Manual alert triggered'),
        severity=data.get('severity', 'medium'),
        traffic_data=data.get('traffic_data')
    )
    return jsonify({'status': 'Alert triggered'})

@alerts_bp.route('/acknowledge/<int:alert_id>', methods=['POST'])
def acknowledge_alert(alert_id):
    """Acknowledge an alert"""
    try:
        # Update alert status in database
        alert_manager.db.acknowledge_alert(alert_id)
        return jsonify({'status': 'Alert acknowledged'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@alerts_bp.route('/summary')
def get_alerts_summary():
    """Get alerts summary"""
    history = alert_manager.get_history(1000)
    
    summary = {
        'total_alerts': len(history),
        'high_severity': len([a for a in history if a['severity'] == 'high']),
        'medium_severity': len([a for a in history if a['severity'] == 'medium']),
        'low_severity': len([a for a in history if a['severity'] == 'low']),
        'alert_types': {}
    }
    
    for alert in history:
        alert_type = alert['type']
        summary['alert_types'][alert_type] = summary['alert_types'].get(alert_type, 0) + 1
    
    return jsonify(summary)
