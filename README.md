# News Aggregator API

A smart news aggregation system that fetches articles from RSS feeds and Reddit, classifies them using LLMs (Ollama), generates vector embeddings for semantic search, and provides a fast search API via Meilisearch.

## Features

*   **Multi-Source Ingestion**: Fetches from various RSS feeds and Reddit subreddits.
*   **AI Classification**: Uses Llama 3.2 to classify articles, generate summaries, and extract keywords.
*   **Hybrid Search**: Combines keyword search with semantic vector search (using `mxbai-embed-large`) for highly relevant results.

## Prerequisites

*   **Docker & Docker Compose**: For running the application stack.
*   **Ollama**: For running the LLM.

## Setup & Installation

### 1. Configure Ollama

You have two options for running Ollama: **Local (Recommended)** or **Docker**.

#### Option A: Run Locally (Recommended)
Running Ollama natively on your host machine is significantly faster.

1.  **Download Ollama**: [https://ollama.com/download](https://ollama.com/download)
2.  **Install Models**:
    ```bash
    ollama pull llama3.2
    ollama pull mxbai-embed-large
    ```
3.  **Start Server**:
    If not running in the background:
    ```bash
    ollama serve
    ```
    Verify at `http://localhost:11434`.

#### Option B: Run in Docker (Alternative)
If you prefer to keep everything containerized or are on Windows without WSL2.

1.  Open `docker-compose.yml`.
2.  Uncomment the `ollama` related configurations.

### 2. Run the Application (Docker)

Build and start the services:

```bash
docker compose up --build
```

This will start three containers:
*   `news-ingestor`: Fetches, classifies, and indexes articles in the background.
*   `news-api`: Serves the search API on port 8000.
*   `meilisearch`: The search engine on port 7700.

### 3. Run the Application (Without Docker)

If you prefer to run the Python services locally:

1.  **Install Meilisearch**:
    Follow the [official guide](https://www.meilisearch.com/docs/learn/getting_started/quick_start) to install and run Meilisearch on port 7700.
    ```bash
    curl -L https://install.meilisearch.com | sh
    ./meilisearch --master-key="aSampleMasterKey"
    ```

2.  **Install Dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Run Ingestor**:
    Open a terminal and run:
    ```bash
    python main.py
    ```

4.  **Run API**:
    Open another terminal and run:
    ```bash
    uvicorn api:app --reload --port 8000
    ```

## Usage

### Search API

You can access the API documentation at: **[http://localhost:8000/docs](http://localhost:8000/docs)**

**Example Search:**
```http
GET /search?q=artificial intelligence&limit=10
```

**Filter by Category:**
```http
GET /search?category=Cybersecurity
```

**Hybrid Search:**
The search uses a `semanticRatio` of 0.4, meaning it balances keyword matching (60%) with semantic understanding (40%).

## Future Improvements / TODOs

*   **Frontend Client**: Build a web interface to display articles and search results.
*   **User Personalization**: Allow users to subscribe to specific topics and save articles.
*   **Advanced Reranking**: Implement a Cross-Encoder reranking step for higher precision.
*   **Testing**: Add unit and integration tests for the API and Ingestor.