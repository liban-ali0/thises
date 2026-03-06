import sqlite3
import os
from datetime import datetime, timedelta
from functools import wraps
import requests
from flask import request, g

DB_PATH = os.path.join(os.path.dirname(__file__), 'analytics.db')

def get_db():
    """Get database connection."""
    if 'db' not in g:
        g.db = sqlite3.connect(DB_PATH)
        g.db.row_factory = sqlite3.Row
    return g.db

def close_db(e=None):
    """Close database connection."""
    db = g.pop('db', None)
    if db is not None:
        db.close()

def init_db():
    """Initialize the database with required tables."""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute('''
        CREATE TABLE IF NOT EXISTS visits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            ip_address TEXT,
            user_agent TEXT,
            path TEXT,
            referrer TEXT,
            country TEXT,
            country_code TEXT,
            city TEXT,
            region TEXT
        )
    ''')

    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_timestamp ON visits(timestamp)
    ''')
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_country ON visits(country)
    ''')
    cursor.execute('''
        CREATE INDEX IF NOT EXISTS idx_path ON visits(path)
    ''')

    conn.commit()
    conn.close()

def get_geolocation(ip_address):
    """Get geolocation data for an IP address using ip-api.com (free, no key required)."""
    # Skip localhost/private IPs
    if ip_address in ('127.0.0.1', 'localhost', '::1') or ip_address.startswith('192.168.') or ip_address.startswith('10.'):
        return {
            'country': 'Local',
            'country_code': 'LO',
            'city': 'Local',
            'region': 'Local'
        }

    try:
        response = requests.get(f'http://ip-api.com/json/{ip_address}', timeout=2)
        if response.status_code == 200:
            data = response.json()
            if data.get('status') == 'success':
                return {
                    'country': data.get('country', 'Unknown'),
                    'country_code': data.get('countryCode', 'XX'),
                    'city': data.get('city', 'Unknown'),
                    'region': data.get('regionName', 'Unknown')
                }
    except Exception:
        pass

    return {
        'country': 'Unknown',
        'country_code': 'XX',
        'city': 'Unknown',
        'region': 'Unknown'
    }

def log_visit():
    """Log a visit to the database."""
    # Skip static files, analytics page, and language switching
    if (request.path.startswith('/static') or
        request.path == '/analytics' or
        request.path.startswith('/set-language')):
        return

    ip_address = request.headers.get('X-Forwarded-For', request.remote_addr)
    if ip_address:
        ip_address = ip_address.split(',')[0].strip()

    user_agent = request.headers.get('User-Agent', '')
    path = request.path
    referrer = request.headers.get('Referer', '')

    # Get geolocation
    geo = get_geolocation(ip_address)

    db = get_db()
    db.execute('''
        INSERT INTO visits (ip_address, user_agent, path, referrer, country, country_code, city, region)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (ip_address, user_agent, path, referrer, geo['country'], geo['country_code'], geo['city'], geo['region']))
    db.commit()

def get_analytics_data():
    """Get analytics summary data."""
    db = get_db()

    # Total visits
    total_visits = db.execute('SELECT COUNT(*) as count FROM visits').fetchone()['count']

    # Unique visitors (by IP)
    unique_visitors = db.execute('SELECT COUNT(DISTINCT ip_address) as count FROM visits').fetchone()['count']

    # Visits today
    today = datetime.now().strftime('%Y-%m-%d')
    visits_today = db.execute(
        'SELECT COUNT(*) as count FROM visits WHERE DATE(timestamp) = ?', (today,)
    ).fetchone()['count']

    # Visits this week
    week_ago = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
    visits_week = db.execute(
        'SELECT COUNT(*) as count FROM visits WHERE DATE(timestamp) >= ?', (week_ago,)
    ).fetchone()['count']

    # Visits by country
    countries = db.execute('''
        SELECT country, country_code, COUNT(*) as count
        FROM visits
        GROUP BY country, country_code
        ORDER BY count DESC
        LIMIT 20
    ''').fetchall()

    # Visits by page
    pages = db.execute('''
        SELECT path, COUNT(*) as count
        FROM visits
        GROUP BY path
        ORDER BY count DESC
        LIMIT 10
    ''').fetchall()

    # Daily visits (last 30 days)
    thirty_days_ago = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
    daily_visits = db.execute('''
        SELECT DATE(timestamp) as date, COUNT(*) as count
        FROM visits
        WHERE DATE(timestamp) >= ?
        GROUP BY DATE(timestamp)
        ORDER BY date
    ''', (thirty_days_ago,)).fetchall()

    # Recent visits
    recent_visits = db.execute('''
        SELECT timestamp, ip_address, path, country, city
        FROM visits
        ORDER BY timestamp DESC
        LIMIT 20
    ''').fetchall()

    return {
        'total_visits': total_visits,
        'unique_visitors': unique_visitors,
        'visits_today': visits_today,
        'visits_week': visits_week,
        'countries': [dict(row) for row in countries],
        'pages': [dict(row) for row in pages],
        'daily_visits': [dict(row) for row in daily_visits],
        'recent_visits': [dict(row) for row in recent_visits]
    }

# Initialize database on module load
init_db()
