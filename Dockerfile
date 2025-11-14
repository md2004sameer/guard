# Minimal Dockerfile for the fraud-detector demo
FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1 \
    POETRY_HOME=/opt/poetry \
    PATH="$POETRY_HOME/bin:$PATH"

WORKDIR /app

# system deps for sklearn
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    git \
    && rm -rf /var/lib/apt/lists/*

# copy requirements first for better caching
COPY requirements.txt /app/requirements.txt
RUN pip install --upgrade pip && pip install --no-cache-dir -r /app/requirements.txt

# copy project
COPY . /app

# Train model during image build so the container has a model ready.
# For large datasets or production, prefer preparing the model externally.
RUN python train.py || true

ENV PORT=8000
EXPOSE ${PORT}

# Run with gunicorn; prefer using $PORT from environment.
CMD ["gunicorn", "app:app", "--bind", "0.0.0.0:${PORT}", "--workers", "2", "--threads", "2", "--log-file", "-"]
