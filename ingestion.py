"""
Feed Ingestion Orchestrator
Coordinates RSS scraping, content extraction, and analysis
"""
import logging
from datetime import datetime
from typing import List, Dict
from sqlalchemy.exc import IntegrityError

from scraper import RSSFeedScraper
from analyzer import CVEDetector, KeywordExtractor
from models import RSSFeed, Article, CVEMention, Keyword
from database import SessionLocal
from config import RSS_FEEDS
from utils import calculate_reliability_score

logger = logging.getLogger(__name__)


class FeedIngestionOrchestrator:
    """
    Orchestrates the complete feed ingestion pipeline
    """
    
    def __init__(self):
        self.scraper = RSSFeedScraper()
        self.cve_detector = CVEDetector()
        self.keyword_extractor = KeywordExtractor(use_spacy=True)
        self.session = SessionLocal()
    
    def initialize_feeds(self):
        """
        Initialize RSS feeds from config if not already present
        """
        logger.info("Initializing RSS feeds from configuration")
        
        for feed_config in RSS_FEEDS:
            # Check if feed already exists
            existing = self.session.query(RSSFeed).filter_by(
                url=feed_config['url']
            ).first()
            
            if not existing:
                feed = RSSFeed(
                    name=feed_config['name'],
                    url=feed_config['url'],
                    category=feed_config['category'],
                    status='active'
                )
                self.session.add(feed)
                logger.info(f"Added feed: {feed_config['name']}")
        
        self.session.commit()
        logger.info("Feed initialization complete")
    
    def ingest_all_feeds(self, extract_full_content: bool = False):
        """
        Ingest all active RSS feeds
        
        Args:
            extract_full_content: Whether to extract full article content
        """
        logger.info("Starting ingestion of all feeds")
        
        feeds = self.session.query(RSSFeed).filter_by(status='active').all()
        
        total_articles = 0
        total_cves = 0
        total_keywords = 0
        
        for feed in feeds:
            try:
                stats = self.ingest_feed(feed, extract_full_content)
                total_articles += stats['articles']
                total_cves += stats['cves']
                total_keywords += stats['keywords']
            except Exception as e:
                logger.error(f"Error ingesting feed {feed.name}: {e}")
                continue
        
        logger.info(f"Ingestion complete: {total_articles} articles, {total_cves} CVEs, {total_keywords} keywords")
        
        return {
            'total_articles': total_articles,
            'total_cves': total_cves,
            'total_keywords': total_keywords
        }
    
    def ingest_feed(self, feed: RSSFeed, extract_full_content: bool = False) -> Dict:
        """
        Ingest a single RSS feed
        
        Args:
            feed: RSSFeed model instance
            extract_full_content: Whether to extract full article content
            
        Returns:
            Dictionary with ingestion statistics
        """
        logger.info(f"Ingesting feed: {feed.name}")
        
        # Update attempt counter
        feed.total_attempts += 1
        
        # Fetch feed
        articles_data, success = self.scraper.fetch_feed(feed.url)
        
        if not success:
            feed.status = 'error'
            self.session.commit()
            return {'articles': 0, 'cves': 0, 'keywords': 0}
        
        # Update success counter
        feed.successful_attempts += 1
        feed.last_fetched = datetime.utcnow()
        feed.status = 'active'
        feed.reliability_score = calculate_reliability_score(
            feed.successful_attempts,
            feed.total_attempts
        )
        
        articles_added = 0
        cves_added = 0
        keywords_added = 0
        
        for article_data in articles_data:
            try:
                # Check if article already exists
                existing = self.session.query(Article).filter_by(
                    url=article_data['url']
                ).first()
                
                if existing:
                    logger.debug(f"Article already exists: {article_data['url']}")
                    continue
                
                # Extract full content if requested
                content = article_data.get('summary', '')
                if extract_full_content:
                    full_content = self.scraper.extract_content(article_data['url'])
                    if full_content:
                        content = full_content
                    self.scraper.rate_limit()  # Rate limiting
                
                # Create article
                article = Article(
                    feed_id=feed.id,
                    title=article_data['title'],
                    url=article_data['url'],
                    author=article_data.get('author', ''),
                    published_date=article_data.get('published_date'),
                    summary=article_data.get('summary', ''),
                    content=content,
                    content_length=len(content)
                )
                
                self.session.add(article)
                self.session.flush()  # Get article ID
                
                # Analyze content
                analysis_text = f"{article.title} {article.summary} {article.content}"
                
                # Extract CVEs
                cves = self.cve_detector.extract_cves(analysis_text)
                for cve_data in cves:
                    cve_mention = CVEMention(
                        article_id=article.id,
                        cve_id=cve_data['cve_id'],
                        context=cve_data.get('context', ''),
                        severity=cve_data.get('severity')
                    )
                    self.session.add(cve_mention)
                    cves_added += 1
                
                # Extract keywords
                keywords = self.keyword_extractor.extract_keywords(analysis_text)
                for keyword_data in keywords:
                    keyword = Keyword(
                        article_id=article.id,
                        keyword=keyword_data['keyword'],
                        frequency=keyword_data['frequency'],
                        category=keyword_data['category'],
                        confidence=keyword_data.get('confidence', 1.0)
                    )
                    self.session.add(keyword)
                    keywords_added += 1
                
                articles_added += 1
                logger.debug(f"Added article: {article.title}")
                
            except IntegrityError as e:
                logger.warning(f"Integrity error (duplicate?): {e}")
                self.session.rollback()
                continue
            except Exception as e:
                logger.error(f"Error processing article: {e}")
                self.session.rollback()
                continue
        
        # Commit all changes for this feed
        self.session.commit()
        
        logger.info(f"Feed {feed.name}: {articles_added} new articles, {cves_added} CVEs, {keywords_added} keywords")
        
        return {
            'articles': articles_added,
            'cves': cves_added,
            'keywords': keywords_added
        }
    
    def close(self):
        """
        Close database session
        """
        self.session.close()


def run_ingestion(extract_full_content: bool = False):
    """
    Main function to run feed ingestion
    
    Args:
        extract_full_content: Whether to extract full article content
    """
    from utils import setup_logging
    setup_logging()
    
    orchestrator = FeedIngestionOrchestrator()
    
    try:
        # Initialize feeds from config
        orchestrator.initialize_feeds()
        
        # Ingest all feeds
        stats = orchestrator.ingest_all_feeds(extract_full_content)
        
        print("\n" + "="*60)
        print("INGESTION COMPLETE")
        print("="*60)
        print(f"Total Articles: {stats['total_articles']}")
        print(f"Total CVEs: {stats['total_cves']}")
        print(f"Total Keywords: {stats['total_keywords']}")
        print("="*60 + "\n")
        
    finally:
        orchestrator.close()


if __name__ == '__main__':
    import argparse
    
    parser = argparse.ArgumentParser(description='RSS Feed Ingestion')
    parser.add_argument(
        '--full-content',
        action='store_true',
        help='Extract full article content (slower)'
    )
    
    args = parser.parse_args()
    
    run_ingestion(extract_full_content=args.full_content)
