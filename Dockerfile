FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

COPY pyproject.toml README.md mcp_server.py ./
RUN pip install --no-cache-dir . \
    && useradd --create-home --shell /usr/sbin/nologin mcpuser

USER mcpuser

ENTRYPOINT ["eu-kyb-aml-mcp"]
