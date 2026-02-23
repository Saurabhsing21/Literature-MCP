FROM python:3.12-slim AS builder

RUN pip install --no-cache-dir uv
WORKDIR /app
COPY . .
RUN uv sync --frozen --no-dev

FROM python:3.12-slim
RUN useradd -m -u 1000 appuser && mkdir -p /app && chown -R appuser:appuser /app
WORKDIR /app
COPY --from=builder --chown=appuser:appuser /app /app
USER appuser
ENV PATH="/app/.venv/bin:${PATH}"
EXPOSE 8002
CMD ["literature-mcp"]
