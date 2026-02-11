"""
Simple Web Dashboard for Placement Bot
View applications, stats, and bot status
"""

from flask import Flask, render_template, jsonify
import json
from datetime import datetime
import os

app = Flask(__name__)


def load_applications():
    """Load applications log"""
    try:
        with open('applications_log.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return []


def load_config():
    """Load user configuration"""
    try:
        with open('user_config.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {}


@app.route('/')
def dashboard():
    """Main dashboard page"""
    applications = load_applications()
    config = load_config()
    
    # Calculate stats
    total_applications = len(applications)
    pending = sum(1 for app in applications if app.get('status') == 'pending')
    
    # Get recent applications (last 10)
    recent_apps = sorted(applications, key=lambda x: x.get('timestamp', ''), reverse=True)[:10]
    
    stats = {
        'total': total_applications,
        'pending': pending,
        'today': sum(1 for app in applications if datetime.fromisoformat(app.get('timestamp', '2020-01-01')).date() == datetime.now().date())
    }
    
    html = f"""
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Placement Bot Dashboard</title>
        <style>
            * {{
                margin: 0;
                padding: 0;
                box-sizing: border-box;
            }}
            
            body {{
                font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
                padding: 20px;
            }}
            
            .container {{
                max-width: 1200px;
                margin: 0 auto;
            }}
            
            h1 {{
                color: white;
                text-align: center;
                margin-bottom: 30px;
                font-size: 2.5em;
            }}
            
            .stats-grid {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
                gap: 20px;
                margin-bottom: 30px;
            }}
            
            .stat-card {{
                background: white;
                padding: 25px;
                border-radius: 15px;
                box-shadow: 0 10px 30px rgba(0,0,0,0.2);
                text-align: center;
            }}
            
            .stat-number {{
                font-size: 3em;
                font-weight: bold;
                color: #667eea;
                display: block;
                margin-bottom: 10px;
            }}
            
            .stat-label {{
                color: #666;
                font-size: 1.1em;
            }}
            
            .profile-card {{
                background: white;
                padding: 30px;
                border-radius: 15px;
                box-shadow: 0 10px 30px rgba(0,0,0,0.2);
                margin-bottom: 30px;
            }}
            
            .profile-card h2 {{
                color: #667eea;
                margin-bottom: 20px;
                border-bottom: 2px solid #667eea;
                padding-bottom: 10px;
            }}
            
            .profile-info {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
                gap: 15px;
            }}
            
            .info-item {{
                padding: 10px;
                background: #f8f9fa;
                border-radius: 8px;
            }}
            
            .info-label {{
                font-weight: bold;
                color: #555;
                margin-bottom: 5px;
            }}
            
            .info-value {{
                color: #333;
            }}
            
            .applications-card {{
                background: white;
                padding: 30px;
                border-radius: 15px;
                box-shadow: 0 10px 30px rgba(0,0,0,0.2);
            }}
            
            .applications-card h2 {{
                color: #667eea;
                margin-bottom: 20px;
                border-bottom: 2px solid #667eea;
                padding-bottom: 10px;
            }}
            
            .application-item {{
                border-left: 4px solid #667eea;
                padding: 15px;
                margin-bottom: 15px;
                background: #f8f9fa;
                border-radius: 0 8px 8px 0;
                transition: transform 0.2s;
            }}
            
            .application-item:hover {{
                transform: translateX(5px);
            }}
            
            .app-company {{
                font-size: 1.3em;
                font-weight: bold;
                color: #333;
                margin-bottom: 5px;
            }}
            
            .app-role {{
                color: #667eea;
                margin-bottom: 10px;
            }}
            
            .app-details {{
                display: flex;
                gap: 20px;
                flex-wrap: wrap;
                margin-top: 10px;
            }}
            
            .app-detail {{
                color: #666;
                font-size: 0.9em;
            }}
            
            .status-badge {{
                display: inline-block;
                padding: 5px 15px;
                border-radius: 20px;
                font-size: 0.8em;
                font-weight: bold;
            }}
            
            .status-pending {{
                background: #ffc107;
                color: #000;
            }}
            
            .refresh-btn {{
                position: fixed;
                bottom: 30px;
                right: 30px;
                background: #667eea;
                color: white;
                padding: 15px 30px;
                border: none;
                border-radius: 50px;
                font-size: 1em;
                cursor: pointer;
                box-shadow: 0 5px 20px rgba(0,0,0,0.3);
                transition: all 0.3s;
            }}
            
            .refresh-btn:hover {{
                background: #764ba2;
                transform: translateY(-2px);
                box-shadow: 0 7px 25px rgba(0,0,0,0.4);
            }}
            
            .no-data {{
                text-align: center;
                padding: 40px;
                color: #999;
                font-size: 1.1em;
            }}
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🤖 Placement Bot Dashboard</h1>
            
            <div class="stats-grid">
                <div class="stat-card">
                    <span class="stat-number">{stats['total']}</span>
                    <span class="stat-label">Total Applications</span>
                </div>
                <div class="stat-card">
                    <span class="stat-number">{stats['pending']}</span>
                    <span class="stat-label">Pending</span>
                </div>
                <div class="stat-card">
                    <span class="stat-number">{stats['today']}</span>
                    <span class="stat-label">Today</span>
                </div>
            </div>
            
            <div class="profile-card">
                <h2>👤 Your Profile</h2>
                <div class="profile-info">
                    <div class="info-item">
                        <div class="info-label">Name</div>
                        <div class="info-value">{config.get('personal_info', {}).get('full_name', 'Not set')}</div>
                    </div>
                    <div class="info-item">
                        <div class="info-label">Email</div>
                        <div class="info-value">{config.get('personal_info', {}).get('email', 'Not set')}</div>
                    </div>
                    <div class="info-item">
                        <div class="info-label">College</div>
                        <div class="info-value">{config.get('personal_info', {}).get('college', 'Not set')}</div>
                    </div>
                    <div class="info-item">
                        <div class="info-label">CGPA</div>
                        <div class="info-value">{config.get('academic_info', {}).get('cgpa', 'Not set')}</div>
                    </div>
                    <div class="info-item">
                        <div class="info-label">Department</div>
                        <div class="info-value">{config.get('personal_info', {}).get('department', 'Not set')}</div>
                    </div>
                    <div class="info-item">
                        <div class="info-label">Min CTC</div>
                        <div class="info-value">{config.get('preferences', {}).get('min_ctc', 0)} LPA</div>
                    </div>
                </div>
            </div>
            
            <div class="applications-card">
                <h2>📝 Recent Applications</h2>
    """
    
    if recent_apps:
        for app in recent_apps:
            timestamp = datetime.fromisoformat(app.get('timestamp', '2020-01-01'))
            html += f"""
                <div class="application-item">
                    <div class="app-company">{app.get('company', 'Unknown Company')}</div>
                    <div class="app-role">{app.get('role', 'N/A')}</div>
                    <div class="app-details">
                        <span class="app-detail">💰 {app.get('ctc', 'N/A')} LPA</span>
                        <span class="app-detail">📅 {timestamp.strftime('%d %b %Y, %I:%M %p')}</span>
                        <span class="status-badge status-{app.get('status', 'pending')}">{app.get('status', 'pending').upper()}</span>
                    </div>
                    {f'<div style="margin-top: 10px;"><a href="{app.get("link")}" target="_blank" style="color: #667eea;">View Application Link →</a></div>' if app.get('link') else ''}
                </div>
            """
    else:
        html += '<div class="no-data">No applications yet. The bot is monitoring for opportunities! 🔍</div>'
    
    html += """
            </div>
            
            <button class="refresh-btn" onclick="location.reload()">🔄 Refresh</button>
        </div>
        
        <script>
            // Auto-refresh every 30 seconds
            setTimeout(() => location.reload(), 30000);
        </script>
    </body>
    </html>
    """
    
    return html


@app.route('/api/stats')
def api_stats():
    """API endpoint for stats"""
    applications = load_applications()
    
    stats = {
        'total': len(applications),
        'pending': sum(1 for app in applications if app.get('status') == 'pending'),
        'today': sum(1 for app in applications if datetime.fromisoformat(app.get('timestamp', '2020-01-01')).date() == datetime.now().date()),
        'this_week': sum(1 for app in applications if (datetime.now() - datetime.fromisoformat(app.get('timestamp', '2020-01-01'))).days <= 7)
    }
    
    return jsonify(stats)


@app.route('/api/applications')
def api_applications():
    """API endpoint for applications list"""
    applications = load_applications()
    return jsonify(applications)


if __name__ == '__main__':
    print("=" * 60)
    print("Placement Bot Dashboard")
    print("=" * 60)
    print("\nDashboard URL: http://localhost:5000")
    print("\nPress Ctrl+C to stop\n")
    
    app.run(debug=True, port=5000)
