import logging
import os
import signal
import time
import hashlib
import requests
from urllib.parse import urlparse
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import List, Optional
import feedparser
from bs4 import BeautifulSoup
from sqlalchemy.orm import Session
from database import SessionLocal, Article, engine, Base
from classifier import classify_article
from search import setup_search_index, index_article

SUBREDDITS = ["technology", "netsec"]
RSS_FEEDS = ["https://techcrunch.com/feed/", "https://feeds.arstechnica.com/arstechnica/index", "https://www.theverge.com/rss/index.xml"]
USER_AGENT = os.getenv("USER_AGENT", "nexthink-news-aggregator/1.0")
POLL_INTERVAL = int(os.getenv("POLL_INTERVAL", "600"))

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logger = logging.getLogger(__name__)

@dataclass
class NewsArticle:
    id: str
    title: str
    content: str
    url: str
    source: str
    published_at: str
    category: str = "NA"
    author: Optional[str] = None
    summary: str = ""
    keywords: str = ""

def clean_html(raw_html: str) -> str:
    return BeautifulSoup(raw_html, "html.parser").get_text(separator=" ", strip=True)

def get_date(entry) -> str:
    ts = entry.get('updated_parsed') or entry.get('published_parsed')
    if ts:
        return datetime(*ts[:6], tzinfo=timezone.utc).isoformat()
    
    return datetime.now(timezone.utc).isoformat()

def get_source(url: str) -> str:
    try:
        domain = urlparse(url).netloc
        return domain.replace("www.", "").split(".")[0].capitalize()
    except:
        return "Unknown"

def fetch_reddit_content(url: str) -> str:
    try:
        response = requests.get(url, headers={'User-Agent': USER_AGENT}, timeout=10)
        if response.status_code == 200:
            soup = BeautifulSoup(response.content, 'html.parser')
            paragraphs = soup.find_all('p')
            text = ' '.join([p.get_text() for p in paragraphs])
            
            return text 
    except Exception as e:
        logger.warning(f"Failed to fetch content from {url}: {e}")
    
    return ""

def fetch_feed(url: str, is_reddit: bool = False) -> List[NewsArticle]:
    try:
        feed = feedparser.parse(url, agent=USER_AGENT)
        articles = []
        
        for entry in feed.entries:
            try:
                raw_content = ""
                if hasattr(entry, 'content'):
                    raw_content = entry.content[0].value
                elif hasattr(entry, 'summary'):
                    raw_content = entry.summary
                elif hasattr(entry, 'description'):
                    raw_content = entry.description
                
                if is_reddit:
                    soup = BeautifulSoup(raw_content, 'html.parser')
                    external_link_tag = soup.find('a', string='[link]')
                    
                    real_content = raw_content
                    if external_link_tag and external_link_tag.get('href'):
                        external_url = external_link_tag['href']
                        real_content = fetch_reddit_content(external_url)
                    
                    raw_content = f"{entry.title}\n\n{real_content}"

                articles.append(NewsArticle(
                    id=hashlib.md5(entry.link.encode()).hexdigest(),
                    title=entry.title,
                    content=clean_html(raw_content),
                    url=entry.link,
                    source=get_source(entry.link),
                    published_at=get_date(entry),
                    author=entry.get('author'),
                ))
            except Exception:
                continue
        
        return articles
    except Exception as e:
        logger.error(f"Failed to fetch article from {url}: {e}")
        return []

def fetch_cycle() -> List[NewsArticle]:
    all_articles = []
    
    for sub in SUBREDDITS:
        url = f"https://www.reddit.com/r/{sub}/new/.rss"
        all_articles.extend(fetch_feed(url, True))

    for url in RSS_FEEDS:
        all_articles.extend(fetch_feed(url, False))
        
    return all_articles

def article_exists(db: Session, article_id: str) -> bool:
    return db.query(Article.id).filter(Article.id == article_id).first() is not None

def save_article(db: Session, article: NewsArticle):
    db_article = Article(
        id=article.id,
        title=article.title,
        content=article.content,
        url=article.url,
        source=article.source,
        published_at=datetime.fromisoformat(article.published_at),
        author=article.author,
        category=article.category,
        summary=article.summary,
        keywords=article.keywords
    )

    db.add(db_article)
    db.commit()
    
    return True

def main():
    running = True
    Base.metadata.create_all(bind=engine)

    def stop(signum, frame):
        nonlocal running
        running = False
        logger.info("Stopping...")

    signal.signal(signal.SIGINT, stop)
    signal.signal(signal.SIGTERM, stop)

    logger.info("Starting...")
    setup_search_index()
    
    while running:
        logger.info("Fetching new articles...")
        articles = fetch_cycle()
        
        new_articles = 0
        with SessionLocal() as db:
            for article in articles:
                if not article_exists(db, article.id):
                    analysis = classify_article(article.content)
                    article.category = analysis.get("category", "Other")
                    article.summary = analysis.get("summary", "")
                    article.keywords = analysis.get("keywords", "")
                    
                    if save_article(db, article):
                        index_article(article)
                        new_articles += 1
                        logger.info(f"Saved & Indexed: [{article.url}] {article.title} ({article.category})")
        
        logger.info(f"Fetched {new_articles} new articles. Sleeping for {POLL_INTERVAL}s...")
        
        for _ in range(POLL_INTERVAL):
            if not running:
                break
            time.sleep(1)

if __name__ == "__main__":
    main()
