import os
import logging
import meilisearch
from datetime import datetime

logger = logging.getLogger(__name__)

MEILI_URL = os.getenv("MEILI_URL", "http://meilisearch:7700")
MEILI_MASTER_KEY = os.getenv("MEILI_MASTER_KEY", "")
OLLAMA_EMBEDDINGS_URL = os.getenv("OLLAMA_EMBEDDINGS_URL", "http://host.docker.internal:11434/api/embeddings")

def get_client():
    return meilisearch.Client(MEILI_URL, MEILI_MASTER_KEY)

def setup_search_index():
    try:
        client = get_client()
        index = client.index("news")
        
        index.update_filterable_attributes(["category", "source"])
        index.update_sortable_attributes(["published_at"])
        
        index.update_settings({
            "embedders": {
                "ollama": {
                    "source": "ollama",
                    "url": OLLAMA_EMBEDDINGS_URL,
                    "model": "mxbai-embed-large",
                    "documentTemplate": "Title: {{doc.title}} | Summary: {{doc.summary}} | Keywords: {{doc.keywords}} | Category: {{doc.category}}"
                }
            }
        })
        
        logger.info("Meilisearch index 'news' configured successfully.")
    except Exception as e:
        logger.warning(f"Failed to setup Meilisearch index: {e}")

def index_article(article):
    try:
        client = get_client()
        index = client.index("news")
        
        document = {
            "id": article.id,
            "title": article.title,
            # "content": article.content,
            "url": article.url,
            "source": article.source,
            "published_at": datetime.fromisoformat(article.published_at).timestamp(),
            "category": article.category,
            "author": article.author,
            "summary": article.summary,
            "keywords": article.keywords
        }
        
        index.add_documents([document])
        
    except Exception as e:
        logger.error(f"Failed to index article {article.id}: {e}")
