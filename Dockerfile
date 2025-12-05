FROM python:3.11-slim AS rag-api

WORKDIR /app

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv

# Copy dependency files
COPY pyproject.toml uv.lock ./

# Install dependencies
RUN uv sync --frozen --no-dev

# Copy application code
COPY rag_engine.py rag_prompts.py app.py ./

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV API_PORT=8000

# Run the application
CMD uv run uvicorn app:app --host 0.0.0.0 --port ${API_PORT}

# -------------------------
# Frontend build + runtime
# -------------------------
FROM oven/bun:1 AS base
WORKDIR /usr/src/app

# install dependencies into temp directory
# this will cache them and speed up future builds
FROM base AS install
RUN mkdir -p /temp/dev
COPY app/package.json app/bun.lock* /temp/dev/
RUN cd /temp/dev && bun install --frozen-lockfile

# install with --production (exclude devDependencies)
RUN mkdir -p /temp/prod
COPY app/package.json app/bun.lock* /temp/prod/
RUN cd /temp/prod && bun install --frozen-lockfile --production

# copy node_modules from temp directory
# then copy all (non-ignored) project files into the image
FROM base AS prerelease
COPY --from=install /temp/dev/node_modules node_modules
COPY app .

# Build arguments for Vite
ARG VITE_RAG_API_BASE_URL=http://localhost:8000
ARG VITE_RAG_STREAM_ENDPOINT=/ask_stream
ARG VITE_RAG_ASK_ENDPOINT=/ask
ARG VITE_RAG_CRAWL_ENDPOINT=/crawl
ENV VITE_RAG_API_BASE_URL=$VITE_RAG_API_BASE_URL
ENV VITE_RAG_STREAM_ENDPOINT=$VITE_RAG_STREAM_ENDPOINT
ENV VITE_RAG_ASK_ENDPOINT=$VITE_RAG_ASK_ENDPOINT
ENV VITE_RAG_CRAWL_ENDPOINT=$VITE_RAG_CRAWL_ENDPOINT

RUN bun run build

# copy production dependencies and source code into final image
FROM base AS rag-ui
WORKDIR /app

COPY --from=install /temp/prod/node_modules node_modules
COPY --from=prerelease /usr/src/app/dist ./dist
COPY --from=prerelease /usr/src/app/server.ts .
COPY --from=prerelease /usr/src/app/server ./server
COPY --from=prerelease /usr/src/app/package.json .

ENV NODE_ENV=production
ENV PORT=4173

EXPOSE 4173

CMD ["bun", "server.ts"]
