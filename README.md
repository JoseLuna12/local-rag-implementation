# Homelab AI RAG API

A powerful, self-hosted Retrieval-Augmented Generation (RAG) API that combines SearXNG for privacy-respecting search, Crawl4AI for efficient web scraping, and Ollama for local LLM inference.

## Overview

This project provides a REST API to:
1.  **Search the web** using a local SearXNG instance.
2.  **Crawl and extract content** from search results using Crawl4AI.
3.  **Answer questions** by feeding the search context to a local LLM via Ollama.
4.  **Crawl specific URLs** and return the content in Markdown or JSON format.

It is designed to run entirely locally (or in a self-hosted environment) using Docker Compose.

## Prerequisites

*   **Docker** & **Docker Compose** installed.
*   **Ollama** running on your host machine (or accessible via network).
    *   Ensure you have the model pulled (default: `gemma3:4b`).
    *   Example: `ollama pull gemma3:4b`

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
    *   `OLLAMA_MODEL`: The LLM model to use (default: `gemma3:4b`).

3.  **Start the services:**
    ```bash
    docker compose up -d --build
    ```
    This will start:
    *   `searxng` (Search Engine)
    *   `crawl4ai` (Crawler)
    *   `rag-api` (Main Application)
    *   `redis` (Cache for SearXNG)

## API Documentation

The API runs on port `8000` by default. You can access the interactive Swagger UI documentation at `http://localhost:8000/docs`.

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
        3.  **`usage`**: Emitted once at the end. Contains generation statistics.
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
