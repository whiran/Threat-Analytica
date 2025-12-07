"""
Intelligence and Analysis Module
- CVE Detection
- Keyword Extraction with NLP
- Threat Categorization
"""
import re
import logging
from typing import List, Dict, Tuple, Optional
from collections import Counter
from datetime import datetime

from config import (
    CVE_PATTERN, MALWARE_KEYWORDS, THREAT_ACTOR_KEYWORDS,
    TECHNIQUE_KEYWORDS, MAX_KEYWORDS, MIN_KEYWORD_FREQUENCY
)
from utils import extract_severity_from_text

logger = logging.getLogger(__name__)


class CVEDetector:
    """
    Detects and extracts CVE IDs from text
    """
    
    def __init__(self):
        self.pattern = re.compile(CVE_PATTERN, re.IGNORECASE)
    
    def extract_cves(self, text: str, extract_context: bool = True) -> List[Dict]:
        """
        Extract CVE IDs from text
        
        Args:
            text: Text to analyze
            extract_context: Whether to extract surrounding context
            
        Returns:
            List of dictionaries with CVE info
        """
        if not text:
            return []
        
        cves = []
        matches = self.pattern.finditer(text)
        
        for match in matches:
            cve_id = match.group(0).upper()  # Normalize to uppercase
            
            cve_info = {
                'cve_id': cve_id,
                'position': match.start()
            }
            
            if extract_context:
                # Extract surrounding text (100 chars before and after)
                start = max(0, match.start() - 100)
                end = min(len(text), match.end() + 100)
                context = text[start:end].strip()
                
                cve_info['context'] = context
                
                # Try to detect severity from context
                severity = extract_severity_from_text(context)
                if severity:
                    cve_info['severity'] = severity
            
            cves.append(cve_info)
        
        # Deduplicate by CVE ID (keep first occurrence)
        seen = set()
        unique_cves = []
        for cve in cves:
            if cve['cve_id'] not in seen:
                seen.add(cve['cve_id'])
                unique_cves.append(cve)
        
        logger.debug(f"Extracted {len(unique_cves)} unique CVEs from text")
        return unique_cves
    
    def count_cves(self, text: str) -> int:
        """
        Count number of CVE mentions in text
        
        Args:
            text: Text to analyze
            
        Returns:
            Count of CVEs
        """
        return len(self.pattern.findall(text))


class KeywordExtractor:
    """
    Extracts and categorizes security keywords from text
    Uses both NLP and predefined keyword lists
    """
    
    def __init__(self, use_spacy: bool = True):
        self.use_spacy = use_spacy
        self.nlp = None
        
        if use_spacy:
            try:
                import spacy
                # Try to load the model
                try:
                    self.nlp = spacy.load('en_core_web_sm')
                    logger.info("spaCy model loaded successfully")
                except OSError:
                    logger.warning("spaCy model not found. Run: python -m spacy download en_core_web_sm")
                    self.use_spacy = False
            except ImportError:
                logger.warning("spaCy not installed. Using regex-based extraction only.")
                self.use_spacy = False
    
    def extract_keywords(self, text: str, max_keywords: int = MAX_KEYWORDS) -> List[Dict]:
        """
        Extract keywords from text
        
        Args:
            text: Text to analyze
            max_keywords: Maximum number of keywords to return
            
        Returns:
            List of keyword dictionaries
        """
        if not text:
            return []
        
        keywords = []
        
        # Extract predefined threat keywords
        threat_keywords = self._extract_threat_keywords(text)
        keywords.extend(threat_keywords)
        
        # Extract using spaCy if available
        if self.use_spacy and self.nlp:
            nlp_keywords = self._extract_nlp_keywords(text)
            keywords.extend(nlp_keywords)
        
        # Count frequency and deduplicate
        keyword_counts = Counter([k['keyword'].lower() for k in keywords])
        
        # Filter by minimum frequency and aggregate
        aggregated = {}
        for keyword_dict in keywords:
            keyword_lower = keyword_dict['keyword'].lower()
            freq = keyword_counts[keyword_lower]
            
            if freq >= MIN_KEYWORD_FREQUENCY:
                if keyword_lower not in aggregated:
                    aggregated[keyword_lower] = {
                        'keyword': keyword_dict['keyword'],
                        'frequency': freq,
                        'category': keyword_dict['category'],
                        'confidence': keyword_dict.get('confidence', 1.0)
                    }
        
        # Sort by frequency and limit
        sorted_keywords = sorted(
            aggregated.values(),
            key=lambda x: x['frequency'],
            reverse=True
        )[:max_keywords]
        
        logger.debug(f"Extracted {len(sorted_keywords)} keywords from text")
        return sorted_keywords
    
    def _extract_threat_keywords(self, text: str) -> List[Dict]:
        """
        Extract predefined threat keywords
        
        Args:
            text: Text to analyze
            
        Returns:
            List of keyword dictionaries
        """
        text_lower = text.lower()
        keywords = []
        
        # Check malware keywords
        for keyword in MALWARE_KEYWORDS:
            if keyword in text_lower:
                keywords.append({
                    'keyword': keyword.capitalize(),
                    'category': 'malware',
                    'confidence': 1.0
                })
        
        # Check threat actor keywords
        for keyword in THREAT_ACTOR_KEYWORDS:
            if keyword in text_lower:
                keywords.append({
                    'keyword': keyword.upper(),
                    'category': 'actor',
                    'confidence': 1.0
                })
        
        # Check technique keywords
        for keyword in TECHNIQUE_KEYWORDS:
            if keyword in text_lower:
                keywords.append({
                    'keyword': keyword.capitalize(),
                    'category': 'technique',
                    'confidence': 1.0
                })
        
        return keywords
    
    def _extract_nlp_keywords(self, text: str) -> List[Dict]:
        """
        Extract keywords using spaCy NLP
        
        Args:
            text: Text to analyze
            
        Returns:
            List of keyword dictionaries
        """
        if not self.nlp:
            return []
        
        keywords = []
        
        # Limit text length for performance
        if len(text) > 10000:
            text = text[:10000]
        
        try:
            doc = self.nlp(text)
            
            # Extract named entities
            for ent in doc.ents:
                if ent.label_ in ['ORG', 'PRODUCT', 'EVENT', 'PERSON']:
                    keywords.append({
                        'keyword': ent.text,
                        'category': 'entity',
                        'confidence': 0.8
                    })
            
            # Extract noun chunks that might be security-relevant
            for chunk in doc.noun_chunks:
                chunk_text = chunk.text.lower()
                
                # Check if chunk contains security-related terms
                security_terms = ['attack', 'vulnerability', 'exploit', 'breach', 'threat', 'malware']
                if any(term in chunk_text for term in security_terms):
                    keywords.append({
                        'keyword': chunk.text,
                        'category': 'general',
                        'confidence': 0.6
                    })
        
        except Exception as e:
            logger.error(f"Error in NLP extraction: {e}")
        
        return keywords


class MetricsCalculator:
    """
    Calculates various security metrics from stored data
    """
    
    def __init__(self, session):
        self.session = session
    
    def calculate_threat_velocity(self, days: int = 7) -> Dict:
        """
        Calculate article ingestion rate over time
        
        Args:
            days: Number of days to analyze
            
        Returns:
            Dictionary with velocity data
        """
        from models import Article
        from datetime import timedelta
        
        end_date = datetime.utcnow()
        start_date = end_date - timedelta(days=days)
        
        # Query articles in time range
        articles = self.session.query(Article).filter(
            Article.fetch_date >= start_date
        ).all()
        
        # Group by day
        daily_counts = Counter()
        for article in articles:
            date_key = article.fetch_date.strftime('%Y-%m-%d')
            daily_counts[date_key] += 1
        
        # Fill in missing days with 0
        current_date = start_date
        while current_date <= end_date:
            date_key = current_date.strftime('%Y-%m-%d')
            if date_key not in daily_counts:
                daily_counts[date_key] = 0
            current_date += timedelta(days=1)
        
        # Sort by date
        sorted_data = sorted(daily_counts.items())
        
        return {
            'dates': [item[0] for item in sorted_data],
            'counts': [item[1] for item in sorted_data],
            'total': len(articles),
            'average': len(articles) / days if days > 0 else 0
        }
    
    def get_top_cves(self, limit: int = 20) -> List[Dict]:
        """
        Get most mentioned CVEs
        
        Args:
            limit: Number of CVEs to return
            
        Returns:
            List of CVE dictionaries with counts
        """
        from models import CVEMention
        from sqlalchemy import func
        
        results = self.session.query(
            CVEMention.cve_id,
            func.count(CVEMention.id).label('count')
        ).group_by(CVEMention.cve_id).order_by(
            func.count(CVEMention.id).desc()
        ).limit(limit).all()
        
        return [{'cve_id': r[0], 'count': r[1]} for r in results]
    
    def get_top_keywords(self, limit: int = 50, category: Optional[str] = None) -> List[Dict]:
        """
        Get most frequent keywords
        
        Args:
            limit: Number of keywords to return
            category: Filter by category (optional)
            
        Returns:
            List of keyword dictionaries with counts
        """
        from models import Keyword
        from sqlalchemy import func
        
        query = self.session.query(
            Keyword.keyword,
            Keyword.category,
            func.sum(Keyword.frequency).label('total_frequency')
        )
        
        if category:
            query = query.filter(Keyword.category == category)
        
        results = query.group_by(
            Keyword.keyword, Keyword.category
        ).order_by(
            func.sum(Keyword.frequency).desc()
        ).limit(limit).all()
        
        return [
            {
                'keyword': r[0],
                'category': r[1],
                'frequency': r[2]
            }
            for r in results
        ]
    
    def get_feed_reliability(self) -> List[Dict]:
        """
        Get reliability metrics for all feeds
        
        Returns:
            List of feed reliability dictionaries
        """
        from models import RSSFeed, Article, CVEMention
        from sqlalchemy import func
        
        feeds = self.session.query(RSSFeed).all()
        
        results = []
        for feed in feeds:
            article_count = self.session.query(func.count(Article.id)).filter(
                Article.feed_id == feed.id
            ).scalar()
            
            # Count unique CVEs from this feed
            unique_cves = self.session.query(func.count(func.distinct(CVEMention.cve_id))).join(
                Article
            ).filter(Article.feed_id == feed.id).scalar() or 0
            
            results.append({
                'name': feed.name,
                'url': feed.url,
                'category': feed.category,
                'article_count': article_count,
                'unique_cves': unique_cves,
                'reliability_score': feed.reliability_score,
                'last_fetched': feed.last_fetched,
                'status': feed.status
            })
        
        return sorted(results, key=lambda x: x['article_count'], reverse=True)
