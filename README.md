# Homelab AI RAG API

A powerful, self-hosted Retrieval-Augmented Generation (RAG) API that combines SearXNG for privacy-respecting search, Crawl4AI for efficient web scraping, and Ollama for local LLM inference.

## Overview

This project provides a REST API to:
1.  **Search the web** using a local SearXNG instance.
2.  **Crawl and extract content** from search results using Crawl4AI.
3.  **Answer questions** by feeding the search context to a local LLM via Ollama.
4.  **Crawl specific URLs** and return the content in Markdown or JSON format.
5.  **Rewrite user queries** with Ollama before searching so SearXNG receives a concise, keyword-focused version that surfaces better sources.

It is designed to run entirely locally (or in a self-hosted environment) using Docker Compose.

## Prerequisites

*   **Docker** & **Docker Compose** installed.
*   **Ollama** running on your host machine (or accessible via network).
    *   Ensure you have the model pulled (default: `ministral-3:8b`).
    *   Example: `ollama pull ministral-3:8b`

## Installation & Setup

1.  **Clone the repository:**
    ```bash
    git clone <your-repo-url>
    cd <your-repo-dir>
    ```

2.  **Configure Environment (Optional):**
    You can modify `docker-compose.yml` or create a `.env` file to change defaults.
    *   `API_PORT`: Port for the RAG API (default: `8000`).
    *   `OLLAMA_HOST`: URL of your Ollama instance (default: `http://host.docker.internal:11434`).
    *   `OLLAMA_MODEL`: The LLM model to use for answer generation (default: `ministral-3:8b`).
    *   `OLLAMA_OPTIMIZER_MODEL`: Optional model dedicated to rewriting queries before search (default: `gemma3:1b`).

3.  **Start the Backend services:**
    ```bash
    docker compose up -d --build
    ```
    This will start:
    *   `searxng` (Search Engine)
    *   `crawl4ai` (Crawler)
    *   `rag-api` (Main Application)
    *   `redis` (Cache for SearXNG)

## Frontend Application

An interactive chat interface built with Vue.js, located in the `app/` directory, allows users to easily interact with the RAG API.

### Features
- Real-time streaming of answers from the RAG API.
- Displays search sources and token usage.
- **Intelligence Stamp**: A subtle display within the search bar showing the primary LLM model in use. Hover over it to see details about the query optimizer and Ollama host.
- History of past queries and responses.

### Configuration

The frontend application connects to the RAG API using the `VITE_RAG_API_BASE_URL` environment variable. This can be set in an `.env` file within the `app/` directory (e.g., `app/.env`).

**Example `app/.env`:**
```
VITE_RAG_API_BASE_URL=http://localhost:8000/api
```
*   `VITE_RAG_API_BASE_URL`: The base URL of the RAG API. If you are running the backend via `docker compose` and accessing the frontend directly (not proxied by the `server.ts` file), it might be `http://localhost:8000/api`. If you are serving the frontend via the `server.ts` (ElysiaJS) proxy, you can set it to `/api` for relative pathing.

### Running the Frontend

1.  **Install dependencies:**
    Navigate to the `app/` directory and install the necessary packages.
    ```bash
    cd app
    npm install # or bun install if using bun
    cd ..
    ```
2.  **Start development server:**
    This will serve the frontend application, typically on `http://localhost:5173`.
    ```bash
    cd app
    npm run dev # or bun run dev
    cd ..
    ```
3.  **Build for production:**
    To create a production-ready build of the frontend. The output will be in `app/dist`.
    ```bash
    cd app
    npm run build # or bun run build
    cd ..
    ```

### Running the Full Stack (Frontend + Backend)

If you are running the `rag-api` with `docker compose up -d` and want to serve the frontend as well, you can start the `server.ts` application which acts as a proxy:

1.  **Ensure backend services are running** (`docker compose up -d`).
2.  **Install dependencies for the proxy server:**
    ```bash
    cd app
    npm install # or bun install
    cd ..
    ```
3.  **Build the frontend assets:**
    ```bash
    cd app
    npm run build # or bun run build
    cd ..
    ```
4.  **Start the proxy server:**
    ```bash
    bun app/server.ts # or node app/server.js if transpiled
    ```
    The proxy server will serve the frontend (from `app/dist`) and proxy `/api/*` requests to your RAG API backend.

## API Documentation

The API runs on port `8000` by default. You can access the interactive Swagger UI documentation at `http://localhost:8000/docs`.

### Query Optimization

Before the search phase, every `/ask` or `/ask_stream` call is sent to Ollama with a lightweight “search strategist” prompt. The rewrite uses the model defined in `OLLAMA_OPTIMIZER_MODEL` (default `gemma3:1b`) and outputs a short, search-engine-friendly string (dropping filler words, emphasizing named entities, etc.). If the rewrite fails, the system automatically falls back to the original question. This keeps the answer focused on the user’s wording while giving SearXNG signals that resemble an expert-crafted query.

### Common Data Models

#### `Source` Object
Represents a source URL with its associated title.
```json
{
  "url": "string",
  "title": "string"
}
```

#### `TokenUsage` Object
Details the token usage for an LLM interaction.
```json
{
  "prompt_eval_count": 0,
  "eval_count": 0
  // Additional token fields may be present depending on the Ollama model response
}
```

#### `ErrorResponse` Object
Standard format for API error responses.
```json
{
  "detail": "string"
}
```

### Endpoints

#### 1. Ask a Question (RAG)
Performs a web search, crawls the top results, and generates an answer using the LLM.

*   **URL:** `/ask`
*   **Method:** `GET`

*   **Request Query Parameters:**
    *   `q` (string, **required**): The question you want to ask.
    *   `max-results` (integer, optional): The maximum number of search results to process for context. Defaults to `5`.

*   **Successful Response (200 OK):**
    Returns a JSON object containing the LLM's answer, a list of sources, the generation time, and token usage.
    *   **Media Type:** `application/json`
    *   **Schema:**
        ```json
        {
          "answer": "string",
          "sources": [
            {
              "url": "string",
              "title": "string"
            }
          ],
          "generation_time": 0.0,
          "token_usage": {
            "prompt_eval_count": 0,
            "eval_count": 0
          }
        }
        ```
    *   **Example:**
        ```json
        {
          "answer": "The capital of France is Paris.",
          "sources": [
            {
              "url": "https://en.wikipedia.org/wiki/Paris",
              "title": "Paris - Wikipedia"
            }
          ],
          "generation_time": 5.23,
          "token_usage": {
            "prompt_eval_count": 150,
            "eval_count": 10
          }
        }
        ```

#### 2. Ask a Question (Streaming)
Performs a web search, crawls the top results, and streams the answer generation.

*   **URL:** `/ask_stream`
*   **Method:** `GET`

*   **Request Query Parameters:**
    *   `q` (string, **required**): The question you want to ask.
    *   `max-results` (integer, optional): The maximum number of search results. Defaults to `5`.

*   **Successful Response (200 OK):**
    Returns a stream of newline-delimited JSON (NDJSON) objects.
    *   **Media Type:** `application/x-ndjson`
    *   **Integration Guide (Frontend):**
        The response is a stream of JSON objects, separated by newlines. You must read the stream chunk by chunk, split by newline characters (`\n`), and parse each non-empty line as JSON.

    *   **Event Types:**
        1.  **`sources`**: Emitted once at the beginning. Contains the list of citations.
            ```json
            {"type": "sources", "data": [{"url": "...", "title": "..."}]}
            ```
        2.  **`chunk`**: Emitted repeatedly. Contains a fragment of the generated answer. Concatenate these to form the full response.
            ```json
            {"type": "chunk", "data": "The "}
            {"type": "chunk", "data": "capital "}
            ...
            ```
        3.  **`status`**: Emitted as the pipeline transitions between phases (`searching`, `reading`, `generating`). Useful for UI indicators.
            ```json
            {"type": "status", "data": {"phase": "reading", "detail": "Collecting evidence (2/4)", "progress": 2, "total": 4}}
            ```
        4.  **`usage`**: Emitted once at the end. Contains generation statistics.
            ```json
            {"type": "usage", "data": {"prompt_eval_count": 150, "eval_count": 10, "generation_time": 5.2}}
            ```

    *   **Example JavaScript Implementation:**
        ```javascript
        async function askQuestionStream(question) {
            const response = await fetch(`/ask_stream?q=${encodeURIComponent(question)}`);
            const reader = response.body.getReader();
            const decoder = new TextDecoder();
            let buffer = '';

            while (true) {
                const { done, value } = await reader.read();
                if (done) break;

                buffer += decoder.decode(value, { stream: true });
                const lines = buffer.split('\n');
                
                // Process all complete lines
                buffer = lines.pop(); // Keep the incomplete line in the buffer

                for (const line of lines) {
                    if (!line.trim()) continue;
                    try {
                        const event = JSON.parse(line);
                        handleEvent(event);
                    } catch (e) {
                        console.error('Error parsing JSON:', e);
                    }
                }
            }
        }

        function handleEvent(event) {
            if (event.type === 'sources') {
                console.log('Sources:', event.data);
            } else if (event.type === 'chunk') {
                document.getElementById('answer').innerText += event.data;
            } else if (event.type === 'usage') {
                console.log('Stats:', event.data);
            }
        }
        ```

#### 3. Crawl a URL
Extracts the main content from a specific URL.

*   **URL:** `/crawl`
*   **Method:** `GET`

*   **Request Query Parameters:**
    *   `url` (string, **required**): The full URL of the page to crawl.
    *   `format` (string, optional): The desired output format for the crawled content.
        *   Allowed values: `markdown` (default), `json`.

*   **Successful Response (200 OK - Markdown):**
    Returns the raw Markdown content of the crawled page.
    *   **Media Type:** `text/markdown`
    *   **Example:**
        ```
        # Example Domain
        This domain is for use in documentation examples without needing permission.
        [Learn more](https://iana.org/domains/example)
        ```

*   **Successful Response (200 OK - JSON):**
    Returns a JSON object containing the URL and its crawled content.
    *   **Media Type:** `application/json`
    *   **Schema:**
        ```json
        {
          "url": "string",
          "content": "string"
        }
        ```
    *   **Example:**
        ```json
        {
          "url": "https://example.com",
          "content": "# Example Domain\nThis domain is for use in documentation examples..."
        }
        ```

#### 3. Health Check
Checks if the API service is running and responsive.

*   **URL:** `/health`
*   **Method:** `GET`

*   **Successful Response (200 OK):**
    Returns a simple status message.
    *   **Media Type:** `application/json`
    *   **Schema:**
        ```json
        {
          "status": "string"
        }
        ```
    *   **Example:**
        ```json
        {
          "status": "ok"
        }
        ```

#### 4. Inspect Configured Models
Reveals which Ollama models and host are currently wired into the pipeline. This is useful for dashboards or frontends that want to reflect the active "primary" (answering) model versus the "optimizer" model used to rewrite search queries.

*   **URL:** `/models`
*   **Method:** `GET`

*   **Successful Response (200 OK):**
    *   **Media Type:** `application/json`
    *   **Schema:**
        ```json
        {
          "primary_model": "string",
          "optimizer_model": "string",
          "ollama_host": "string"
        }
        ```
    *   **Example:**
        ```json
        {
          "primary_model": "ministral-3:8b",
          "optimizer_model": "gemma3:1b",
          "ollama_host": "http://host.docker.internal:11434"
        }
        ```

### Error Responses

The API will return standard HTTP status codes for errors. For client errors (e.g., invalid input), a `4xx` status code will be used. For server-side errors, a `5xx` status code will be returned. The response body for errors will typically follow the `ErrorResponse` schema:

*   **Schema:**
    ```json
    {
      "detail": "string"
    }
    ```
*   **Example (400 Bad Request):**
    ```json
    {
      "detail": "Invalid format. Use 'markdown' or 'json'."
    }
    ```
*   **Example (500 Internal Server Error):**
    ```json
    {
      "detail": "Failed to crawl URL: An internal error occurred."
    }
    ```
