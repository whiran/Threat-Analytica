# 🛡️ Cybersecurity RSS Feed Monitoring Application

Professional POC application for ingesting cybersecurity RSS feeds, performing threat intelligence analysis, and displaying actionable metrics through an interactive dashboard.

## 📋 Features

- **RSS Feed Ingestion**: Automatically fetch articles from multiple cybersecurity news sources
- **Intelligent Content Extraction**: BeautifulSoup-powered web scraping for full article content
- **CVE Detection**: Automatic extraction and tracking of CVE IDs with severity analysis
- **NLP-Powered Keyword Extraction**: spaCy-based entity recognition and keyword categorization
- **Professional Dashboard**: Real-time threat intelligence visualization with Streamlit
- **Metrics Tracking**:
  - **Threat Velocity**: Article ingestion rate over time
  - **CVE Heatmap**: Most mentioned vulnerabilities
  - **Keyword Cloud**: Top malware, threat actors, and techniques
  - **Source Reliability**: Feed performance metrics

## 🚀 Quick Start

### Prerequisites

- Python 3.10 or higher
- pip package manager

### Installation

1. **Clone or navigate to the project directory**:
   ```bash
   cd e:\Cybersecurity\Apps\RSS
   ```

2. **Create a virtual environment**:
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment**:
   - Windows (PowerShell):
     ```powershell
     .\venv\Scripts\Activate.ps1
     ```
   - Windows (CMD):
     ```cmd
     venv\Scripts\activate.bat
     ```

4. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

5. **Download spaCy language model**:
   ```bash
   python -m spacy download en_core_web_sm
   ```

### Initial Setup

1. **Initialize database with sample data** (for testing):
   ```bash
   python populate_sample_data.py
   ```

2. **Or ingest real RSS feeds**:
   ```bash
   python ingestion.py
   ```
   
   For full content extraction (slower but more comprehensive):
   ```bash
   python ingestion.py --full-content
   ```

### Launch Dashboard

```bash
streamlit run app.py
```

The dashboard will open in your browser at `http://localhost:8501`

## 📊 Dashboard Panels

### Threat Velocity
- Line chart showing article ingestion over time
- Identifies spikes in global security activity
- Displays daily average and peak metrics

### CVE Heatmap
- Bar chart of top 20 most mentioned CVEs
- Color-coded by frequency
- Direct links to NVD database for details

### Keyword Cloud
- Word cloud visualization of threat keywords
- Category filtering (malware, actors, techniques, entities)
- Top 50 keywords displayed with frequencies

### Source Reliability
- Table showing all RSS feed sources
- Metrics: article count, unique CVEs, reliability score
- Status indicators for feed health

## 🔧 Configuration

### Adding Custom RSS Feeds

Edit `config.py` to add new RSS feeds:

```python
RSS_FEEDS = [
    {
        'name': 'Your Feed Name',
        'url': 'https://example.com/rss',
        'category': 'news'  # or 'alerts', 'vulnerabilities'
    },
    # ... more feeds
]
```

### Adjusting Analysis Parameters

In `config.py`, customize:

- `CVE_PATTERN`: Regex pattern for CVE detection
- `MALWARE_KEYWORDS`, `THREAT_ACTOR_KEYWORDS`, `TECHNIQUE_KEYWORDS`: Predefined threat terms
- `MAX_KEYWORDS`: Maximum keywords to extract per article
- `MIN_KEYWORD_FREQUENCY`: Minimum occurrence threshold

### Database Configuration

By default, uses SQLite (`cybersecurity_feeds.db`). To migrate to PostgreSQL:

1. Update `DATABASE_URL` in `config.py`:
   ```python
   DATABASE_URL = 'postgresql://user:password@localhost/dbname'
   ```

2. Install PostgreSQL driver:
   ```bash
   pip install psycopg2-binary
   ```

## 🗂️ Project Structure

```
RSS/
├── app.py                      # Streamlit dashboard application
├── ingestion.py                # Feed ingestion orchestrator
├── scraper.py                  # RSS scraper and content extractor
├── analyzer.py                 # CVE detection and NLP analysis
├── models.py                   # SQLAlchemy database models
├── database.py                 # Database session management
├── config.py                   # Configuration settings
├── utils.py                    # Utility functions
├── populate_sample_data.py     # Sample data generator
├── requirements.txt            # Python dependencies
└── cybersecurity_feeds.db      # SQLite database (created on first run)
```

## 🎯 Usage Examples

### Manual Feed Refresh

Run the ingestion script periodically to update with latest articles:

```bash
python ingestion.py
```

### Scheduled Automation

**Windows Task Scheduler**:
1. Create a new task
2. Set trigger (e.g., every 6 hours)
3. Action: `python.exe e:\Cybersecurity\Apps\RSS\ingestion.py`

**Linux/Mac Cron**:
```bash
# Add to crontab (run every 6 hours)
0 */6 * * * /path/to/venv/bin/python /path/to/ingestion.py
```

### Dashboard Customization

Modify `CHART_COLORS` in `config.py` to change visual theme:

```python
CHART_COLORS = {
    'primary': '#YOUR_COLOR',
    'secondary': '#YOUR_COLOR',
    # ... more colors
}
```

## 🛠️ Troubleshooting

### spaCy Model Not Found

**Error**: `OSError: [E050] Can't find model 'en_core_web_sm'`

**Solution**:
```bash
python -m spacy download en_core_web_sm
```

### RSS Feed Parsing Errors

**Symptom**: Feed shows "error" status in dashboard

**Solutions**:
- Check feed URL is accessible
- Verify feed returns valid RSS/Atom XML
- Check logs for specific error messages
- Some feeds may require authentication or have rate limits

### Empty Dashboard

**Symptom**: No data displays in dashboard

**Solutions**:
1. Run sample data populator:
   ```bash
   python populate_sample_data.py
   ```
2. Or run ingestion manually:
   ```bash
   python ingestion.py
   ```

### Database Connection Issues

**Symptom**: `OperationalError: unable to open database file`

**Solutions**:
- Ensure the application has write permissions
- Check `DATABASE_PATH` in `config.py` points to valid directory
- Delete existing database file to reset

## 📈 Metrics Explained

### Threat Velocity
Measures the rate of security article publication over time. Spikes may indicate:
- Major security incidents
- Widespread vulnerability disclosures
- Increased threat actor activity

### CVE Frequency
Tracks which vulnerabilities are getting the most attention. High-frequency CVEs warrant priority investigation.

### Keyword Categories
- **Malware**: Ransomware families, trojan types, malicious software
- **Actor**: APT groups, cybercriminal organizations
- **Technique**: Attack methods (phishing, exploitation, etc.)
- **Entity**: Organizations, products, events from NLP extraction

### Feed Reliability Score
Calculated as: `successful_fetches / total_attempts`
- 1.0 = Perfect reliability
- < 0.8 = May have connectivity or format issues

## 🧪 Development

### Running Tests

```bash
# Test database initialization
python -c "from database import init_db; init_db(); print('✓ Database OK')"

# Test CVE detection
python -c "from analyzer import CVEDetector; d = CVEDetector(); print(d.extract_cves('Found CVE-2024-1234'))"

# Test scraper
python -c "from scraper import RSSFeedScraper; s = RSSFeedScraper(); print('✓ Scraper OK')"
```

### Reset Database

```bash
python -c "from database import reset_database; reset_database()"
```

## 📝 License

This is a Proof of Concept application for cybersecurity monitoring.

## 🤝 Contributing

To extend functionality:
1. Add new RSS feeds to `config.py`
2. Customize threat keywords for your specific use case
3. Extend `analyzer.py` with additional NLP models
4. Add new visualization panels to `app.py`

## 🔗 Resources

- [NIST NVD](https://nvd.nist.gov/) - National Vulnerability Database
- [CISA Alerts](https://www.cisa.gov/cybersecurity-advisories) - US-CERT cybersecurity advisories
- [spaCy Documentation](https://spacy.io/) - NLP library documentation
- [Streamlit Documentation](https://docs.streamlit.io/) - Dashboard framework

---

**Built with** ❤️ **for Cybersecurity Professionals**

*Powered by: Streamlit • feedparser • BeautifulSoup • spaCy • SQLAlchemy • Plotly*
