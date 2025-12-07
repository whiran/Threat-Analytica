"""
Configuration settings for the Cybersecurity RSS Monitoring Application
"""
import os

# Database Configuration
DATABASE_PATH = os.path.join(os.path.dirname(__file__), 'cybersecurity_feeds.db')
DATABASE_URL = f'sqlite:///{DATABASE_PATH}'

# RSS Feed Sources - Common Cybersecurity Feeds
RSS_FEEDS = [
    {
        'name': 'US-CERT Alerts',
        'url': 'https://www.cisa.gov/cybersecurity-advisories/all.xml',
        'category': 'alerts'
    },
    {
        'name': 'NVD Recent CVEs',
        'url': 'https://nvd.nist.gov/feeds/xml/cve/misc/nvd-rss.xml',
        'category': 'vulnerabilities'
    },
    {
        'name': 'Krebs on Security',
        'url': 'https://krebsonsecurity.com/feed/',
        'category': 'news'
    },
    {
        'name': 'Threatpost',
        'url': 'https://threatpost.com/feed/',
        'category': 'news'
    },
    {
        'name': 'The Hacker News',
        'url': 'https://feeds.feedburner.com/TheHackersNews',
        'category': 'news'
    },
    {
        'name': 'Dark Reading',
        'url': 'https://www.darkreading.com/rss.xml',
        'category': 'news'
    },
    {
        'name': 'Bleeping Computer',
        'url': 'https://www.bleepingcomputer.com/feed/',
        'category': 'news'
    },
    {
        'name': 'SecurityWeek',
        'url': 'https://www.securityweek.com/feed/',
        'category': 'news'
    },
]

# Scraping Configuration
USER_AGENT = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
REQUEST_TIMEOUT = 30  # seconds
MAX_RETRIES = 3
RETRY_DELAY = 5  # seconds
RATE_LIMIT_DELAY = 2  # seconds between requests

# Content Extraction
MAX_CONTENT_LENGTH = 50000  # characters
MIN_CONTENT_LENGTH = 100  # characters

# NLP Configuration
SPACY_MODEL = 'en_core_web_sm'  # Download with: python -m spacy download en_core_web_sm
MAX_KEYWORDS = 50
MIN_KEYWORD_FREQUENCY = 2

# CVE Detection
CVE_PATTERN = r'CVE-\d{4}-\d{4,7}'

# Known Threat Keywords (for categorization)
MALWARE_KEYWORDS = [
    'ransomware', 'malware', 'trojan', 'backdoor', 'rootkit', 
    'spyware', 'adware', 'worm', 'virus', 'botnet', 'cryptojacker',
    'lockbit', 'blackcat', 'conti', 'revil', 'emotet', 'trickbot'
]

THREAT_ACTOR_KEYWORDS = [
    'apt', 'apt29', 'apt28', 'apt41', 'lazarus', 'fancy bear', 
    'cozy bear', 'kimsuky', 'sandworm', 'turla', 'carbanak',
    'fin7', 'fin6', 'darkside', 'alphv'
]

TECHNIQUE_KEYWORDS = [
    'phishing', 'exploitation', 'privilege escalation', 'lateral movement',
    'command and control', 'c2', 'data exfiltration', 'credential dumping',
    'brute force', 'sql injection', 'xss', 'zero-day', '0-day',
    'mitm', 'ddos', 'supply chain'
]

# Dashboard Configuration
DASHBOARD_TITLE = '🛡️ Cybersecurity Threat Intelligence Dashboard'
DASHBOARD_ICON = '🛡️'
DEFAULT_TIME_RANGE = 7  # days
REFRESH_INTERVAL = 300  # seconds (5 minutes)

# Chart Colors
CHART_COLORS = {
    'primary': '#00D9FF',
    'secondary': '#FF6B6B',
    'success': '#51CF66',
    'warning': '#FFD93D',
    'danger': '#FF5252',
    'gradient_start': '#667EEA',
    'gradient_end': '#764BA2'
}

# Logging
LOG_LEVEL = 'INFO'
LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
