"""
Database models for the Cybersecurity RSS Monitoring Application
Uses SQLAlchemy ORM for database abstraction
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, Float, ForeignKey, JSON, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

Base = declarative_base()


class RSSFeed(Base):
    """RSS Feed source model"""
    __tablename__ = 'rss_feeds'

    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    url = Column(String(512), nullable=False, unique=True)
    category = Column(String(100))
    last_fetched = Column(DateTime)
    status = Column(String(50), default='active')  # active, error, disabled
    reliability_score = Column(Float, default=1.0)  # 0.0 to 1.0
    total_attempts = Column(Integer, default=0)
    successful_attempts = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationship
    articles = relationship('Article', back_populates='feed', cascade='all, delete-orphan')

    def __repr__(self):
        return f"<RSSFeed(name='{self.name}', url='{self.url}')>"


class Article(Base):
    """Article/Feed entry model"""
    __tablename__ = 'articles'

    id = Column(Integer, primary_key=True)
    feed_id = Column(Integer, ForeignKey('rss_feeds.id'), nullable=False)
    title = Column(String(512), nullable=False)
    url = Column(String(1024), nullable=False, unique=True)
    author = Column(String(255))
    published_date = Column(DateTime)
    fetch_date = Column(DateTime, default=datetime.utcnow)
    summary = Column(Text)
    content = Column(Text)
    content_length = Column(Integer, default=0)
    
    # Relationships
    feed = relationship('RSSFeed', back_populates='articles')
    cve_mentions = relationship('CVEMention', back_populates='article', cascade='all, delete-orphan')
    keywords = relationship('Keyword', back_populates='article', cascade='all, delete-orphan')

    def __repr__(self):
        return f"<Article(title='{self.title[:50]}...', url='{self.url}')>"


class CVEMention(Base):
    """CVE mention extracted from articles"""
    __tablename__ = 'cve_mentions'

    id = Column(Integer, primary_key=True)
    article_id = Column(Integer, ForeignKey('articles.id'), nullable=False)
    cve_id = Column(String(50), nullable=False)  # e.g., CVE-2024-1234
    context = Column(Text)  # Surrounding text for context
    severity = Column(String(50))  # critical, high, medium, low (if detected)
    first_seen = Column(DateTime, default=datetime.utcnow)
    
    # Relationship
    article = relationship('Article', back_populates='cve_mentions')

    def __repr__(self):
        return f"<CVEMention(cve_id='{self.cve_id}', article_id={self.article_id})>"


class Keyword(Base):
    """Keywords/entities extracted from articles"""
    __tablename__ = 'keywords'

    id = Column(Integer, primary_key=True)
    article_id = Column(Integer, ForeignKey('articles.id'), nullable=False)
    keyword = Column(String(255), nullable=False)
    frequency = Column(Integer, default=1)
    category = Column(String(50))  # malware, actor, technique, general
    confidence = Column(Float, default=1.0)
    extracted_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationship
    article = relationship('Article', back_populates='keywords')

    def __repr__(self):
        return f"<Keyword(keyword='{self.keyword}', category='{self.category}')>"


class MetricsSnapshot(Base):
    """Periodic snapshots of aggregated metrics for performance"""
    __tablename__ = 'metrics_snapshots'

    id = Column(Integer, primary_key=True)
    timestamp = Column(DateTime, default=datetime.utcnow, nullable=False)
    total_articles = Column(Integer, default=0)
    total_feeds = Column(Integer, default=0)
    unique_cves = Column(Integer, default=0)
    top_cves = Column(JSON)  # List of {cve_id, count}
    top_keywords = Column(JSON)  # List of {keyword, count, category}
    feed_stats = Column(JSON)  # Feed reliability and article counts
    velocity_data = Column(JSON)  # Article counts per time bucket
    
    def __repr__(self):
        return f"<MetricsSnapshot(timestamp='{self.timestamp}', articles={self.total_articles})>"
