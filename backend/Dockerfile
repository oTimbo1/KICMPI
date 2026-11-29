FROM python:3.12-slim

# ffmpeg is the only heavy addition (media preparation — C7). No models,
# no GPU, no weights inside the app containers.
RUN apt-get update \
    && apt-get install -y --no-install-recommends ffmpeg \
    && rm -rf /var/lib/apt/lists/*

ENV PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PYTHONDONTWRITEBYTECODE=1

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app ./app

# Data lives on Docker volumes (see docker-compose.yml)
RUN mkdir -p /data/uploads /data/config
VOLUME ["/data/uploads", "/data/config"]

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
