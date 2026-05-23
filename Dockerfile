FROM python:3.13-slim

COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

ENV UV_LINK_MODE=copy \
    UV_COMPILE_BYTECODE=1 \
    UV_PROJECT_ENVIRONMENT=/app/.venv \
    PATH="/app/.venv/bin:$PATH"

WORKDIR /app

COPY pyproject.toml uv.lock README.md ./
COPY src/ src/
COPY tests/ tests/
COPY public/ public/

RUN uv sync --frozen --no-dev

ENTRYPOINT ["uv", "run", "--no-dev", "--frozen", "chaotic_shop"]
