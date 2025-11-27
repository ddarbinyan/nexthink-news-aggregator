import os
from typing import Optional
from fastapi import FastAPI, HTTPException, Query
import meilisearch

app = FastAPI(title="Nexthink News Aggregator API")

MEILI_URL = os.getenv("MEILI_URL", "http://meilisearch:7700")
MEILI_MASTER_KEY = os.getenv("MEILI_MASTER_KEY", "")

def get_client():
    return meilisearch.Client(MEILI_URL, MEILI_MASTER_KEY)

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.get("/search")
def search_articles(
    q: Optional[str] = Query(None, description="Search query"),
    category: Optional[str] = Query(None, description="Filter by category"),
    limit: int = Query(20, description="Number of results to return")
):
    try:
        client = get_client()
        index = client.index("news")
        
        search_params = {
            "limit": limit,
            "hybrid": {
                "semanticRatio": 0.4,
                "embedder": "ollama"
            },
            "rankingScoreThreshold": 0.75,
            "showRankingScore": True,
        }
        
        if category:
            search_params["filter"] = f"category = '{category}'"
            
        query_string = q if q else ""
        results = index.search(query_string, search_params)
        return results
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
