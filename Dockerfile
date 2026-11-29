FROM ghcr.io/astral-sh/uv:0.13.10@sha256:a3ea1357342c1a4bf9a0c53a3deb1b55379aefa037338d8113d5771efa01774f AS uv
FROM python:3.14-slim@sha256:f57c4c23b985d95deea5bc5249e2f9c8a512b4cc9d5d3fd31900cbd2f5f0a604
COPY --from=uv /uv /usr/local/bin/uv
ENV UV_COMPILE_BYTECODE=1 UV_LINK_MODE=copy PATH=/opt/agent/.venv/bin:$PATH
WORKDIR /opt/agent
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-default-groups --group models --no-install-project
COPY app ./app
COPY deploy ./deploy
RUN uv sync --locked --no-default-groups --group models && useradd --uid 10001 --create-home agent \
    && mkdir -p /var/lib/agent /var/lib/agent-backups /run/agent \
    && chown 10001:10001 /var/lib/agent /var/lib/agent-backups /run/agent \
    && chmod 700 /var/lib/agent /var/lib/agent-backups /run/agent
USER 10001:10001
EXPOSE 8767
HEALTHCHECK --interval=15s --timeout=3s CMD ["python", "-c", "import urllib.request; urllib.request.urlopen('http://127.0.0.1:8767/ready', timeout=2)"]
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8767"]
