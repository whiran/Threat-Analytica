"""
Utility functions for the Cybersecurity RSS Monitoring Application
"""
import logging
import re
from datetime import datetime, timedelta
from typing import Optional
import hashlib

# Configure logging
def setup_logging(log_level='INFO'):
    """
    Setup application logging
    """
    logging.basicConfig(
        level=getattr(logging, log_level),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )


def clean_text(text: str) -> str:
    """
    Clean and normalize text content
    
    Args:
        text: Raw text to clean
        
    Returns:
        Cleaned text
    """
    if not text:
        return ""
    
    # Remove excessive whitespace
    text = re.sub(r'\s+', ' ', text)
    
    # Remove special characters but keep basic punctuation
    text = re.sub(r'[^\w\s\.,!?;:\-\(\)\[\]\'\"\/]', '', text)
    
    # Trim
    text = text.strip()
    
    return text


def extract_domain(url: str) -> Optional[str]:
    """
    Extract domain from URL
    
    Args:
        url: Full URL
        
    Returns:
        Domain name or None
    """
    pattern = r'https?://(?:www\.)?([^/]+)'
    match = re.search(pattern, url)
    return match.group(1) if match else None


def is_valid_url(url: str) -> bool:
    """
    Validate URL format
    
    Args:
        url: URL to validate
        
    Returns:
        True if valid, False otherwise
    """
    pattern = r'^https?://[^\s/$.?#].[^\s]*$'
    return bool(re.match(pattern, url))


def truncate_text(text: str, max_length: int = 200, suffix: str = '...') -> str:
    """
    Truncate text to specified length
    
    Args:
        text: Text to truncate
        max_length: Maximum length
        suffix: Suffix to add if truncated
        
    Returns:
        Truncated text
    """
    if len(text) <= max_length:
        return text
    return text[:max_length - len(suffix)] + suffix


def format_datetime(dt: Optional[datetime], format_str: str = '%Y-%m-%d %H:%M:%S') -> str:
    """
    Format datetime object to string
    
    Args:
        dt: Datetime object
        format_str: Format string
        
    Returns:
        Formatted datetime string
    """
    if not dt:
        return 'N/A'
    return dt.strftime(format_str)


def parse_datetime(date_str: str) -> Optional[datetime]:
    """
    Parse datetime string to datetime object
    Handles multiple common formats
    
    Args:
        date_str: Date string to parse
        
    Returns:
        Datetime object or None if parsing fails
    """
    if not date_str:
        return None
    
    formats = [
        '%Y-%m-%d %H:%M:%S',
        '%Y-%m-%dT%H:%M:%S',
        '%Y-%m-%dT%H:%M:%SZ',
        '%Y-%m-%d',
        '%a, %d %b %Y %H:%M:%S %Z',
        '%a, %d %b %Y %H:%M:%S %z',
    ]
    
    for fmt in formats:
        try:
            return datetime.strptime(date_str, fmt)
        except ValueError:
            continue
    
    return None


def calculate_time_ago(dt: datetime) -> str:
    """
    Calculate human-readable time difference
    
    Args:
        dt: Datetime to compare with now
        
    Returns:
        Human-readable time difference (e.g., "2 hours ago")
    """
    if not dt:
        return 'Unknown'
    
    now = datetime.utcnow()
    diff = now - dt
    
    if diff.days > 365:
        years = diff.days // 365
        return f"{years} year{'s' if years > 1 else ''} ago"
    elif diff.days > 30:
        months = diff.days // 30
        return f"{months} month{'s' if months > 1 else ''} ago"
    elif diff.days > 0:
        return f"{diff.days} day{'s' if diff.days > 1 else ''} ago"
    elif diff.seconds > 3600:
        hours = diff.seconds // 3600
        return f"{hours} hour{'s' if hours > 1 else ''} ago"
    elif diff.seconds > 60:
        minutes = diff.seconds // 60
        return f"{minutes} minute{'s' if minutes > 1 else ''} ago"
    else:
        return "Just now"


def generate_article_hash(url: str, title: str) -> str:
    """
    Generate unique hash for article (for deduplication)
    
    Args:
        url: Article URL
        title: Article title
        
    Returns:
        MD5 hash string
    """
    content = f"{url}|{title}".encode('utf-8')
    return hashlib.md5(content).hexdigest()


def get_time_range_filter(days: int) -> datetime:
    """
    Get datetime for filtering based on days ago
    
    Args:
        days: Number of days to go back
        
    Returns:
        Datetime object representing the start of the time range
    """
    return datetime.utcnow() - timedelta(days=days)


def chunk_list(lst: list, chunk_size: int) -> list:
    """
    Split list into chunks
    
    Args:
        lst: List to chunk
        chunk_size: Size of each chunk
        
    Returns:
        List of chunks
    """
    return [lst[i:i + chunk_size] for i in range(0, len(lst), chunk_size)]


def calculate_reliability_score(successful: int, total: int) -> float:
    """
    Calculate reliability score for RSS feed
    
    Args:
        successful: Number of successful fetches
        total: Total number of attempts
        
    Returns:
        Reliability score between 0.0 and 1.0
    """
    if total == 0:
        return 1.0
    return round(successful / total, 2)


def extract_severity_from_text(text: str) -> Optional[str]:
    """
    Extract CVE severity from text context
    
    Args:
        text: Text containing potential severity information
        
    Returns:
        Severity level (critical, high, medium, low) or None
    """
    text_lower = text.lower()
    
    if any(word in text_lower for word in ['critical', 'severe', 'emergency']):
        return 'critical'
    elif any(word in text_lower for word in ['high', 'important', 'serious']):
        return 'high'
    elif any(word in text_lower for word in ['medium', 'moderate']):
        return 'medium'
    elif any(word in text_lower for word in ['low', 'minor']):
        return 'low'
    
    return None
