## Investigation UI

This frontend turns the local RAG API into a focused “investigation surface.” Every query fires the streaming `/ask_stream` endpoint, streams the synthesized answer into a dedicated card, and lays out the primary sources underneath so users can inspect the evidence. A minimalist search-bar-at-the-top layout keeps each query isolated—no multi-turn threads, just ask → inspect → move on. Behind the scenes we keep a lightweight SQLite history (for suggestions and quick recall) and respect the original API contracts so it can slot into the existing stack.

### Tech

- [Vue 3](https://vuejs.org/) + [Vite](https://vitejs.dev/) + [TypeScript](https://www.typescriptlang.org/)
- [Pinia](https://pinia.vuejs.org/) for global UI/config state
- Bun's native `bun:sqlite` driver + an [Elysia](https://elysiajs.com/) Bun server to persist history/suggestions locally and serve the production SPA
- [Bun](https://bun.sh/) for dependency management, dev server, and the lightweight production server

### Development

```bash
cd app
cp .env.example .env                # tweak API URLs as needed
bun install
bun run api                         # terminal 1: history sqlite service
bun run dev                         # terminal 2: Vite dev server + UI
```

The UI expects the API described in the repository README (`/ask`, `/ask_stream`, `/crawl`) and defaults to `http://localhost:8000`. Adjust the env vars if the API runs elsewhere.
The `/history` endpoint is served from the Bun runtime (proxied by Vite during development) and uses the local SQLite database, so history & suggestions work during both development and production.

### Building

```bash
bun run build      # type-check + production build
bun start          # serves the dist/ folder via Bun
```

### Docker

The root `Dockerfile` now includes a dedicated `rag-ui` stage so everything is built from a single source. Use Docker Compose (`docker compose up rag-ui rag-api`) or build the UI image directly:

```bash
docker build --target rag-ui -t rag-ui .
docker run --rm -p 4173:4173 rag-ui
```

### Features

- Hero search bar that docks to the top after the first query
- Streaming answer card with numbered source pills that scroll to the matching result
- Traditional web-results list with hover/focus states
- Skeletons + ambient loading feedback
- Local SQLite-backed history with click-to-rerun and typeahead suggestions
- Lightweight preference drawer (toggle streaming, max results)

### Component Overview

- `SearchBar.vue` — Dockable query input with inline loading state and suggestion list that mirrors the history store for quick recall.
- `AnswerCard.vue` — Streams Markdown-formatted responses, shows token usage, and exposes focus pills that sync with the results list.
- `ResultList.vue` — Ordered evidence column that highlights whichever source is selected from the answer card, keeping research context visible.
- `HistoryPanel.vue` — SQLite-backed history feed that refreshes, reruns, and deletes saved investigations in reverse chronological order.
- `AppSettings.vue` — Minimal preferences drawer that lets investigators toggle streaming behavior and cap the number of fetched sources.
- `ModelStatus.vue` — Glass panel under the hero that pings `/models` and surfaces which Ollama host, primary model, and optimizer model are currently wired in so operators can confirm the stack at a glance.
