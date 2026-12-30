# Pull slim Debian-based Python image
FROM python:3.13-slim

# Install curl, then uv
RUN apt-get update \
    && apt-get install -y --no-install-recommends curl ca-certificates \
    && curl -LsSf https://astral.sh/uv/install.sh | sh \
    && rm -rf /var/lib/apt/lists/*

ENV PATH="/root/.local/bin:$PATH"

WORKDIR /app

# Copy over and install requirements for project
COPY uv.lock pyproject.toml ./
RUN uv sync --locked --no-dev --no-install-project

COPY main.py ./
COPY recipes/ recipes/

CMD ["uv", "run", "--no-sync", "fastapi", "run", "--host", "0.0.0.0", "--port", "8080"]
