import sqlite3
import os
from datetime import datetime, timedelta
from ipaddress import ip_address as parse_address
from flask import request, g

DB_PATH = os.path.join(os.path.dirname(__file__), 'analytics.db')
PAGE_PATHS = ('/', '/services')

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

def location_labels(address):
    """Classify private addresses locally and leave other locations unknown."""
    try:
        local = parse_address(address).is_private
    except ValueError:
        local = False
    if local:
        return 'Local', 'LO', 'Local', 'Local'
    return 'Unknown', 'XX', 'Unknown', 'Unknown'


def log_visit():
    """Log a visit to the database."""
    if request.method != 'GET' or request.path not in PAGE_PATHS:
        return

    ip_address = request.remote_addr or ''
    if ip_address in ('127.0.0.1', '::1'):
        ip_address = request.headers.get('X-Real-IP', ip_address)

    user_agent = request.headers.get('User-Agent', '')
    path = request.path
    referrer = request.headers.get('Referer', '')

    country, country_code, city, region = location_labels(ip_address)

    db = get_db()
    db.execute('''
        INSERT INTO visits (ip_address, user_agent, path, referrer, country, country_code, city, region)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (ip_address, user_agent, path, referrer, country, country_code, city, region))
    db.commit()

def get_analytics_data():
    """Get analytics summary data."""
    db = get_db()

    def page_query(sql, parameters=()):
        return db.execute(
            "WITH page_visits AS (SELECT * FROM visits WHERE path IN (?, ?)) " + sql,
            (*PAGE_PATHS, *parameters),
        )

    # Total visits
    total_visits = page_query('SELECT COUNT(*) as count FROM page_visits').fetchone()['count']

    # Unique visitors (by IP)
    unique_visitors = page_query('SELECT COUNT(DISTINCT ip_address) as count FROM page_visits').fetchone()['count']

    # Visits today
    local_date = datetime.now().date()
    today = local_date.isoformat()
    visits_today = page_query(
        "SELECT COUNT(*) as count FROM page_visits WHERE DATE(timestamp, 'localtime') = ?", (today,)
    ).fetchone()['count']

    # Visits this week
    week_ago = (local_date - timedelta(days=6)).isoformat()
    visits_week = page_query(
        "SELECT COUNT(*) as count FROM page_visits WHERE DATE(timestamp, 'localtime') BETWEEN ? AND ?", (week_ago, today)
    ).fetchone()['count']

    # Visits by country
    countries = page_query('''
        SELECT country, country_code, COUNT(*) as count
        FROM page_visits
        GROUP BY country, country_code
        ORDER BY count DESC
        LIMIT 20
    ''').fetchall()

    # Visits by page
    pages = page_query('''
        SELECT path, COUNT(*) as count
        FROM page_visits
        GROUP BY path
        ORDER BY count DESC
        LIMIT 10
    ''').fetchall()

    # Daily visits (last 30 days)
    thirty_days_ago = (local_date - timedelta(days=29)).isoformat()
    daily_visits = page_query('''
        SELECT DATE(timestamp, 'localtime') as date, COUNT(*) as count
        FROM page_visits
        WHERE DATE(timestamp, 'localtime') BETWEEN ? AND ?
        GROUP BY DATE(timestamp, 'localtime')
        ORDER BY date
    ''', (thirty_days_ago, today)).fetchall()

    # Recent visits
    recent_visits = page_query('''
        SELECT timestamp, path, country, city
        FROM page_visits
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
