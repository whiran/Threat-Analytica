"""
Sample Data Populator
Creates sample cybersecurity articles for testing the dashboard
"""
import logging
from datetime import datetime, timedelta
import random

from database import SessionLocal, init_db
from models import RSSFeed, Article, CVEMention, Keyword
from utils import setup_logging

logger = logging.getLogger(__name__)


def populate_sample_data():
    """
    Populate database with sample cybersecurity data
    """
    setup_logging()
    
    # Initialize database
    init_db()
    
    session = SessionLocal()
    
    # Sample RSS feed
    feed = session.query(RSSFeed).filter_by(name='Sample Security Feed').first()
    if not feed:
        feed = RSSFeed(
            name='Sample Security Feed',
            url='https://example.com/feed',
            category='test',
            status='active',
            reliability_score=0.95,
            total_attempts=100,
            successful_attempts=95
        )
        session.add(feed)
        session.commit()
    
    # Sample articles with cybersecurity content
    sample_articles = [
        {
            'title': 'Critical Zero-Day Vulnerability CVE-2024-1234 Exploited in the Wild',
            'summary': 'Security researchers discovered a critical remote code execution vulnerability affecting millions of devices.',
            'content': 'A critical zero-day vulnerability CVE-2024-1234 has been discovered and actively exploited by threat actors. The vulnerability allows remote code execution and affects web servers worldwide. Security teams recommend immediate patching.',
            'keywords': [
                ('Zero-Day', 'technique'), ('Remote Code Execution', 'technique'), 
                ('Critical', 'general'), ('Exploitation', 'technique')
            ],
            'cves': ['CVE-2024-1234'],
            'days_ago': 1
        },
        {
            'title': 'LockBit Ransomware Gang Targets Healthcare Sector',
            'summary': 'The LockBit ransomware group has launched a campaign targeting healthcare organizations.',
            'content': 'LockBit ransomware operators have intensified attacks on healthcare facilities. The campaign involves phishing emails and exploitation of CVE-2023-5678. Organizations should enhance security measures.',
            'keywords': [
                ('LockBit', 'malware'), ('Ransomware', 'malware'), 
                ('Phishing', 'technique'), ('Healthcare', 'general')
            ],
            'cves': ['CVE-2023-5678'],
            'days_ago': 2
        },
        {
            'title': 'APT29 Linked to Supply Chain Attack Using Trojan',
            'summary': 'Russian threat actor APT29 has been attributed to sophisticated supply chain attacks.',
            'content': 'APT29, also known as Cozy Bear, has deployed advanced trojan malware through compromised software updates. The campaign demonstrates sophisticated techniques including lateral movement and data exfiltration.',
            'keywords': [
                ('APT29', 'actor'), ('Supply Chain', 'technique'), 
                ('Trojan', 'malware'), ('Lateral Movement', 'technique'),
                ('Data Exfiltration', 'technique')
            ],
            'cves': [],
            'days_ago': 3
        },
        {
            'title': 'Multiple CVEs Patched in Microsoft Security Update',
            'summary': 'Microsoft releases patches for CVE-2024-2222, CVE-2024-3333, and CVE-2024-4444.',
            'content': 'Microsoft Patch Tuesday addresses critical vulnerabilities CVE-2024-2222, CVE-2024-3333, and CVE-2024-4444. These vulnerabilities affect Windows operating system and could lead to privilege escalation and remote code execution.',
            'keywords': [
                ('Microsoft', 'general'), ('Patch', 'general'), 
                ('Privilege Escalation', 'technique')
            ],
            'cves': ['CVE-2024-2222', 'CVE-2024-3333', 'CVE-2024-4444'],
            'days_ago': 4
        },
        {
            'title': 'Emotet Botnet Resurfaces with New Capabilities',
            'summary': 'The Emotet malware has returned with enhanced propagation techniques.',
            'content': 'Emotet botnet has resurfaced after takedown attempts. The new variant includes improved evasion techniques and targets financial institutions. Security experts warn of increased phishing campaigns.',
            'keywords': [
                ('Emotet', 'malware'), ('Botnet', 'malware'), 
                ('Phishing', 'technique'), ('Evasion', 'technique')
            ],
            'cves': [],
            'days_ago': 5
        },
        {
            'title': 'SQL Injection Vulnerability CVE-2024-5555 Found in Popular CMS',
            'summary': 'Critical SQL injection flaw discovered in widely-used content management system.',
            'content': 'A critical SQL injection vulnerability CVE-2024-5555 has been identified in a popular CMS platform. The flaw could allow attackers to extract sensitive database information. Patches are available.',
            'keywords': [
                ('SQL Injection', 'technique'), ('CMS', 'general'), 
                ('Database', 'general')
            ],
            'cves': ['CVE-2024-5555'],
            'days_ago': 6
        },
        {
            'title': 'DDoS Attacks Surge Targeting Financial Sector',
            'summary': 'Distributed denial of service attacks have increased 300% against banks.',
            'content': 'Financial institutions face unprecedented DDoS attacks using IoT botnets. The attacks demonstrate sophisticated techniques including amplification and multi-vector approaches.',
            'keywords': [
                ('DDoS', 'technique'), ('Botnet', 'malware'), 
                ('Financial', 'general'), ('IoT', 'general')
            ],
            'cves': [],
            'days_ago': 7
        },
        {
            'title': 'New Backdoor Malware Discovered by Security Researchers',
            'summary': 'Advanced persistent backdoor targeting government agencies identified.',
            'content': 'Security researchers have uncovered a sophisticated backdoor malware with advanced command and control capabilities. The malware uses encrypted C2 communications and evades detection.',
            'keywords': [
                ('Backdoor', 'malware'), ('Command and Control', 'technique'), 
                ('C2', 'technique'), ('Government', 'general')
            ],
            'cves': [],
            'days_ago': 8
        },
        {
            'title': 'Browser Zero-Day CVE-2024-6666 Under Active Exploitation',
            'summary': 'Chrome and Edge users urged to update immediately due to active attacks.',
            'content': 'A zero-day vulnerability CVE-2024-6666 in browser engines is being actively exploited. The high severity flaw allows remote code execution through malicious websites.',
            'keywords': [
                ('Zero-Day', 'technique'), ('Browser', 'general'), 
                ('Remote Code Execution', 'technique')
            ],
            'cves': ['CVE-2024-6666'],
            'days_ago': 9
        },
        {
            'title': 'FIN7 Group Launches Spear Phishing Campaign',
            'summary': 'Cybercriminal group FIN7 targets retail companies with credential theft.',
            'content': 'FIN7 threat actor group has initiated sophisticated spear phishing campaigns. The attacks aim to steal credentials and deploy additional malware payloads for financial gain.',
            'keywords': [
                ('FIN7', 'actor'), ('Spear Phishing', 'technique'), 
                ('Credential Dumping', 'technique'), ('Retail', 'general')
            ],
            'cves': [],
            'days_ago': 10
        }
    ]
    
    logger.info("Creating sample articles...")
    
    for article_data in sample_articles:
        # Create article
        pub_date = datetime.utcnow() - timedelta(days=article_data['days_ago'])
        
        article = Article(
            feed_id=feed.id,
            title=article_data['title'],
            url=f"https://example.com/article-{article_data['days_ago']}",
            published_date=pub_date,
            fetch_date=pub_date,
            summary=article_data['summary'],
            content=article_data['content'],
            content_length=len(article_data['content'])
        )
        
        session.add(article)
        session.flush()
        
        # Add CVEs
        for cve_id in article_data['cves']:
            severity = random.choice(['critical', 'high', 'medium', 'low'])
            cve = CVEMention(
                article_id=article.id,
                cve_id=cve_id,
                context=article_data['content'][:200],
                severity=severity
            )
            session.add(cve)
        
        # Add keywords
        for keyword_text, category in article_data['keywords']:
            keyword = Keyword(
                article_id=article.id,
                keyword=keyword_text,
                frequency=random.randint(1, 5),
                category=category,
                confidence=0.9
            )
            session.add(keyword)
    
    session.commit()
    session.close()
    
    logger.info("Sample data populated successfully!")
    print("\n" + "="*60)
    print("SAMPLE DATA POPULATION COMPLETE")
    print("="*60)
    print(f"Created {len(sample_articles)} sample articles")
    print("Database is ready for testing the dashboard")
    print("="*60 + "\n")


if __name__ == '__main__':
    populate_sample_data()
