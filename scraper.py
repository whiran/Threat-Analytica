"""
RSS Feed Scraper - Fetches and parses RSS feeds
"""
import feedparser
import requests
from bs4 import BeautifulSoup
import logging
import time
from datetime import datetime
from typing import List, Dict, Optional, Tuple
from urllib.parse import urljoin
import re

from config import (
    USER_AGENT, REQUEST_TIMEOUT, MAX_RETRIES, RETRY_DELAY,
    RATE_LIMIT_DELAY, MAX_CONTENT_LENGTH, MIN_CONTENT_LENGTH
)
from utils import clean_text, is_valid_url, extract_domain

logger = logging.getLogger(__name__)


class RSSFeedScraper:
    """
    RSS Feed scraper with content extraction capabilities
    """
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({'User-Agent': USER_AGENT})
    
    def fetch_feed(self, feed_url: str) -> Tuple[List[Dict], bool]:
        """
        Fetch and parse RSS feed
        
        Args:
            feed_url: URL of the RSS feed
            
        Returns:
            Tuple of (list of article dictionaries, success status)
        """
        logger.info(f"Fetching feed: {feed_url}")
        
        try:
            # Parse feed with feedparser
            feed = feedparser.parse(feed_url)
            
            # Check for errors
            if feed.bozo and not feed.entries:
                logger.error(f"Error parsing feed {feed_url}: {feed.bozo_exception}")
                return [], False
            
            articles = []
            
            for entry in feed.entries:
                try:
                    article = self._parse_entry(entry)
                    if article:
                        articles.append(article)
                except Exception as e:
                    logger.warning(f"Error parsing entry: {e}")
                    continue
            
            logger.info(f"Successfully fetched {len(articles)} articles from {feed_url}")
            return articles, True
            
        except Exception as e:
            logger.error(f"Error fetching feed {feed_url}: {e}")
            return [], False
    
    def _parse_entry(self, entry) -> Optional[Dict]:
        """
        Parse individual RSS entry
        
        Args:
            entry: Feedparser entry object
            
        Returns:
            Dictionary with article data or None
        """
        # Extract URL
        url = entry.get('link', '')
        if not url or not is_valid_url(url):
            return None
        
        # Extract title
        title = entry.get('title', 'Untitled')
        
        # Extract published date
        published_date = None
        if hasattr(entry, 'published_parsed') and entry.published_parsed:
            try:
                published_date = datetime(*entry.published_parsed[:6])
            except:
                pass
        
        # Extract summary/description
        summary = entry.get('summary', '') or entry.get('description', '')
        if summary:
            summary = self._clean_html(summary)
        
        # Extract author
        author = entry.get('author', '') or entry.get('creator', '')
        
        return {
            'url': url,
            'title': clean_text(title),
            'summary': clean_text(summary),
            'author': author,
            'published_date': published_date,
        }
    
    def extract_content(self, article_url: str, retry_count: int = 0) -> Optional[str]:
        """
        Extract full content from article URL using BeautifulSoup
        
        Args:
            article_url: URL of the article
            retry_count: Current retry attempt
            
        Returns:
            Extracted content or None
        """
        if retry_count >= MAX_RETRIES:
            logger.error(f"Max retries reached for {article_url}")
            return None
        
        try:
            logger.debug(f"Extracting content from: {article_url}")
            
            # Fetch page
            response = self.session.get(
                article_url,
                timeout=REQUEST_TIMEOUT,
                allow_redirects=True
            )
            response.raise_for_status()
            
            # Parse HTML
            soup = BeautifulSoup(response.content, 'lxml')
            
            # Remove script and style elements
            for element in soup(['script', 'style', 'nav', 'footer', 'header', 'aside']):
                element.decompose()
            
            # Try to find main content
            content = self._extract_main_content(soup)
            
            if content and len(content) >= MIN_CONTENT_LENGTH:
                # Truncate if too long
                if len(content) > MAX_CONTENT_LENGTH:
                    content = content[:MAX_CONTENT_LENGTH]
                
                return clean_text(content)
            
            return None
            
        except requests.RequestException as e:
            logger.warning(f"Request error for {article_url}: {e}")
            
            # Retry with exponential backoff
            if retry_count < MAX_RETRIES:
                time.sleep(RETRY_DELAY * (retry_count + 1))
                return self.extract_content(article_url, retry_count + 1)
            
            return None
        
        except Exception as e:
            logger.error(f"Error extracting content from {article_url}: {e}")
            return None
    
    def _extract_main_content(self, soup: BeautifulSoup) -> str:
        """
        Extract main content from HTML soup
        
        Args:
            soup: BeautifulSoup object
            
        Returns:
            Extracted text content
        """
        # Try common content containers
        content_selectors = [
            'article',
            'main',
            '[class*="content"]',
            '[class*="article"]',
            '[class*="post"]',
            '[id*="content"]',
            '[id*="article"]',
        ]
        
        for selector in content_selectors:
            elements = soup.select(selector)
            if elements:
                # Get text from all matching elements
                texts = [elem.get_text(separator=' ', strip=True) for elem in elements]
                content = ' '.join(texts)
                
                if len(content) >= MIN_CONTENT_LENGTH:
                    return content
        
        # Fallback: get all paragraph text
        paragraphs = soup.find_all('p')
        if paragraphs:
            content = ' '.join([p.get_text(strip=True) for p in paragraphs])
            return content
        
        # Last resort: get all text
        return soup.get_text(separator=' ', strip=True)
    
    def _clean_html(self, html_content: str) -> str:
        """
        Clean HTML tags from content
        
        Args:
            html_content: HTML string
            
        Returns:
            Cleaned text
        """
        soup = BeautifulSoup(html_content, 'lxml')
        return soup.get_text(separator=' ', strip=True)
    
    def rate_limit(self):
        """
        Apply rate limiting between requests
        """
        time.sleep(RATE_LIMIT_DELAY)
