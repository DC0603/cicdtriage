# syntax=docker/dockerfile:1
# Ultra-lightweight multi-stage build
FROM python:3.11-alpine as builder

# Install only essential build dependencies
RUN apk add --no-cache --virtual .build-deps \
    gcc \
    musl-dev \
    libffi-dev \
    openssl-dev \
    python3-dev \
    build-base \
    && pip install --upgrade pip

WORKDIR /app
COPY requirements.txt ./

# Install packages and clean up in same layer
RUN pip install --no-cache-dir --user -r requirements.txt \
    && find /root/.local -name "*.pyc" -delete \
    && find /root/.local -name "__pycache__" -type d -exec rm -rf {} + \
    && apk del .build-deps

# Ultra-minimal production stage
FROM python:3.11-alpine

# Install system dependencies and create user in one layer
RUN apk add --no-cache curl \
    && adduser -D -s /bin/sh appuser \
    && rm -rf /var/cache/apk/*

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/home/appuser/.local/bin:$PATH"

WORKDIR /app

# Copy installed packages to user's home directory
COPY --from=builder /root/.local /home/appuser/.local

# Copy only source code (exclude unnecessary files)
COPY src/ ./src/
COPY requirements.txt ./

# Fix ownership for the non-root user
RUN chown -R appuser:appuser /app /home/appuser/.local
USER appuser

EXPOSE 8000
ENV PORT=8000

CMD ["uvicorn", "src.main:app", "--host", "0.0.0.0", "--port", "8000"]
