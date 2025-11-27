import os
import requests
import logging
import json

logger = logging.getLogger(__name__)

CATEGORIES = [
    "Cybersecurity",
    "Artificial Intelligence & Emerging Tech",
    "Software & Development",
    "Hardware & Devices",
    "Tech Industry & Business",
    "Other"
]

OLLAMA_GENERATE_URL = os.getenv("OLLAMA_GENERATE_URL", "http://host.docker.internal:11434/api/generate")
MODEL = "llama3.2"

def classify_article(content: str) -> dict:
    prompt = f"""
    You are a tech news analyzer. Analyze the following article content and return a JSON object with three fields:
    1. "category": Exactly one of these categories: {', '.join(CATEGORIES)}.
    2. "summary": A concise 3-4 sentence summary of the article.
    3. "keywords": A comma-separated string of 5-10 important keywords or tags.

    Article Content:
    {content[:5000]}

    Return ONLY the valid JSON object. Do not add any explanation or extra text.
    """

    try:
        response = requests.post(
            OLLAMA_GENERATE_URL,
            json={
                "model": MODEL,
                "prompt": prompt,
                "stream": False,
                "format": "json"
            },
        )
        response.raise_for_status()
        result_json = response.json().get("response", "{}")
        
        try:
            data = json.loads(result_json)
            category = data.get("category", "Other")
            found_cat = "Other"
            for cat in CATEGORIES:
                if cat.lower() in category.lower():
                    found_cat = cat
                    break
            data["category"] = found_cat
            
            return data
            
        except json.JSONDecodeError:
            logger.error(f"Failed to parse JSON from Ollama: {result_json}")
            return {"category": "Other", "summary": "", "keywords": ""}

    except requests.exceptions.RequestException as e:
        logger.error(f"Classification failed: {e}")
        return {"category": "Other", "summary": "", "keywords": ""}
