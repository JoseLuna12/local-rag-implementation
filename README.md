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

#### 2. Crawl a URL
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
