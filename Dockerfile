FROM ghcr.io/astral-sh/uv:0.13.10 AS uv
FROM python:3.14-slim
COPY --from=uv /uv /usr/local/bin/uv
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy PATH=/opt/agent/.venv/bin:$PATH
WORKDIR /opt/agent
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-default-groups --no-install-project
COPY app ./app
RUN uv sync --locked --no-default-groups && useradd --uid 10001 --create-home agent
USER 10001:10001
EXPOSE 8767
HEALTHCHECK --interval=15s --timeout=3s CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8767/ready', timeout=2)"]
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8767"]
