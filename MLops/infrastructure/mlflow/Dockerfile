FROM python:3.12-slim

COPY --from=ghcr.io/astral-sh/uv:latest \
    /uv /uvx /bin/

WORKDIR /app

ENV UV_PYTHON_DOWNLOADS=never

ENV UV_COMPILE_BYTECODE=0

ENV UV_LINK_MODE=copy

COPY pyproject.toml uv.lock ./

RUN uv sync --locked --no-dev --no-install-project

ENV PATH="/app/.venv/bin:$PATH"

EXPOSE 5000

ENTRYPOINT ["mlflow"]

CMD ["server", "--host", "0.0.0.0", "--port", "5000"]
