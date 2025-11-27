import os
import requests
import logging

logger = logging.getLogger(__name__)

CATEGORIES = [
    "Cybersecurity",
    "Artificial Intelligence & Emerging Tech",
    "Software & Development",
    "Hardware & Devices",
    "Tech Industry & Business",
    "Other"
]

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://host.docker.internal:11434/api/generate")
MODEL = "llama3.2"

def classify_article(content: str) -> str:
    prompt = f"""
    You are a tech news classifier. Categorize the following article content into exactly one of these categories:
    {', '.join(CATEGORIES)}

    Article Content:
    {content}

    Return ONLY the category name. The category should only be one of the categories listed above. Do not add any explanation or extra text.
    """

    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL,
                "prompt": prompt,
                "stream": False
            },
        )
        response.raise_for_status()
        category = response.json().get("response", "").strip()
        logger.info(f"Classification result: {category}")
        
        for cat in CATEGORIES:
            if cat.lower() in category.lower():
                return cat

        return "Other"

    except requests.exceptions.RequestException as e:
        logger.error(f"Classification failed: {e}")
        return "Other"
    except Exception as e:
        logger.error(f"Unexpected error during classification: {e}")
        return "Other"
