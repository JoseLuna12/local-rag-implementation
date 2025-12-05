FROM python:3.11-slim

WORKDIR /app

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /bin/uv

# Copy dependency files
COPY pyproject.toml uv.lock ./

# Install dependencies
# Using --system to install into the system python environment since this is a container
RUN uv sync --frozen --no-dev

# Copy application code
COPY main.py app.py ./

# Set environment variables
ENV PYTHONUNBUFFERED=1
ENV API_PORT=8000

# Run the application
CMD uv run uvicorn app:app --host 0.0.0.0 --port ${API_PORT}
