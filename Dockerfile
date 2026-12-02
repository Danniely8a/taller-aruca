# syntax=docker/dockerfile:1.7

# ---------- 1) Build del frontend (Vite -> dist) ----------
FROM node:22-alpine AS frontend
WORKDIR /app/frontend
COPY frontend/package.json frontend/package-lock.json* ./
RUN npm install --no-audit --no-fund
COPY frontend/ ./
RUN npm run build

# ---------- 2) Dependencias Python ----------
FROM python:3.12-slim AS deps
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends gcc libpq-dev \
    && rm -rf /var/lib/apt/lists/*
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt gunicorn

# ---------- 3) Runtime ----------
FROM python:3.12-slim AS runner
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    TZ=America/Caracas
RUN apt-get update && apt-get install -y --no-install-recommends libpq5 tzdata \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --create-home --uid 1001 app
WORKDIR /app

COPY --from=deps /usr/local /usr/local
COPY --chown=app:app backend/ ./backend/
COPY --from=frontend --chown=app:app /app/frontend/dist ./frontend/dist
COPY requirements.txt ./

USER app
WORKDIR /app/backend
EXPOSE 5000
CMD ["sh", "-c", "gunicorn app:app --bind 0.0.0.0:${PORT:-5000} --workers 3 --timeout 120"]
