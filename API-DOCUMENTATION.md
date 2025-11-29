# IDS Monitoring API Documentation

## Base URL
\`\`\`
http://localhost:5000
\`\`\`

## REST Endpoints

### Statistics
**GET** `/api/stats`
- Returns current traffic statistics and class counters
- Response:
\`\`\`json
{
  "class_counters": {
    "BENIGN": 1234,
    "DDoS": 45,
    "DoS Hulk": 23,
    "PortScan": 12
  },
  "total_traffic": 1314,
  "model_status": {
    "model_loaded": true,
    "mode": "production"
  }
}
\`\`\`

### Traffic History
**GET** `/api/traffic-history?limit=100&offset=0`
- Returns historical traffic records
- Query Parameters:
  - `limit` (optional, default: 100) - Number of records
  - `offset` (optional, default: 0) - Pagination offset

### Alerts
**GET** `/api/alerts?limit=50`
- Returns alert history
- Query Parameters:
  - `limit` (optional, default: 50) - Number of alerts

**GET** `/api/alerts/summary`
- Returns alert summary statistics

**POST** `/api/alerts/trigger`
- Manually trigger an alert
- Body:
\`\`\`json
{
  "type": "Manual Alert",
  "message": "Test alert",
  "severity": "high",
  "traffic_data": { ... }
}
\`\`\`

### Analytics
**GET** `/api/statistics?time_range=3600`
- Returns traffic statistics grouped by class
- Query Parameters:
  - `time_range` (optional, default: 3600) - Time range in seconds

**GET** `/api/top-sources?limit=20&time_range=86400`
- Returns top source IPs

**GET** `/api/top-destinations?limit=20&time_range=86400`
- Returns top destination IPs

**GET** `/api/attack-timeline?time_range=86400`
- Returns timeline of detected attacks

### Reports
**GET** `/api/generate-report?type=daily`
- Generates daily or weekly report
- Query Parameters:
  - `type` - 'daily' or 'weekly'

**GET** `/api/export-csv`
- Exports traffic data as CSV

## WebSocket Events

### Client → Server Events

**connect**
- Initial connection event

**request_stats**
- Request current statistics

**cleanup_data**
- Trigger data cleanup

### Server → Client Events

**response**
- Connection response
\`\`\`json
{
  "data": "Connected to IDS monitoring",
  "model_status": { ... }
}
\`\`\`

**stats_update**
- Updated statistics
\`\`\`json
{
  "class_counters": { ... },
  "total_traffic": 1314
}
\`\`\`

**traffic_update**
- New traffic prediction
\`\`\`json
{
  "traffic": {
    "timestamp": "2025-01-15T10:30:00",
    "src_ip": "192.168.1.100",
    "dst_ip": "203.0.113.50",
    "protocol": "TCP",
    "predicted_label": "BENIGN",
    "confidence": 0.95,
    "is_malicious": false
  },
  "class_counters": { ... },
  "total_traffic": 1314
}
\`\`\`

**new_alert**
- New alert triggered
\`\`\`json
{
  "alert_type": "DDoS",
  "severity": "high",
  "confidence": 0.98,
  "src_ip": "198.51.100.50"
}
\`\`\`

## Error Responses

All errors return standard HTTP status codes with JSON body:

\`\`\`json
{
  "error": "Error message",
  "status": 400
}
\`\`\`

Common status codes:
- 200: OK
- 400: Bad Request
- 404: Not Found
- 500: Internal Server Error

## Rate Limiting

API calls are limited to:
- 1000 requests per minute per IP
- WebSocket connections limited to 1 per client

## Authentication

Currently no authentication required. For production, add:

\`\`\`python
@app.before_request
def check_auth():
    token = request.headers.get('Authorization')
    if not token or not validate_token(token):
        return {'error': 'Unauthorized'}, 401
