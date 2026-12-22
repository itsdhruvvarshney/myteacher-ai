FROM python:3.12-slim AS base
WORKDIR /srv/backend
COPY pyproject.toml .
RUN --mount=type=cache,target=/root/.cache/pip pip install --timeout 120 --retries 5 ".[test]"
FROM base AS api
COPY . .
ENV PYTHONPATH=/srv/backend PYTHONDONTWRITEBYTECODE=1
USER 10001
CMD ["uvicorn", "app.main:create_app", "--factory", "--host", "0.0.0.0", "--no-access-log", "--no-proxy-headers"]

FROM base AS compiler
RUN --mount=type=cache,target=/var/cache/apt,sharing=locked \
    --mount=type=cache,target=/var/lib/apt/lists,sharing=locked \
    apt-get -o Acquire::Retries=4 update && apt-get -o Acquire::Retries=4 install -y --no-install-recommends \
    libreoffice-impress fonts-liberation2 fonts-crosextra-carlito fonts-crosextra-caladea fonts-noto-core libseccomp2
COPY . .
ENV PYTHONPATH=/srv/backend PYTHONDONTWRITEBYTECODE=1
USER 10001
CMD ["uvicorn", "app.main:create_app", "--factory", "--host", "0.0.0.0", "--no-access-log", "--no-proxy-headers"]
