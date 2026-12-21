FROM python:3.12-slim
WORKDIR /srv/backend
COPY pyproject.toml .
RUN pip install --no-cache-dir ".[test]"
COPY . .
ENV PYTHONPATH=/srv/backend PYTHONDONTWRITEBYTECODE=1
USER 10001
CMD ["uvicorn", "app.main:create_app", "--factory", "--host", "0.0.0.0", "--no-access-log", "--no-proxy-headers"]
