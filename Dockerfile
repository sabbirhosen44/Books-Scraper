FROM python:3.11-slim

# OS-level dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
        curl \
        build-essential \
        libssl-dev \
        libffi-dev \
    && rm -rf /var/lib/apt/lists/*

# Working directory
WORKDIR /app

# Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Project source
COPY . .

# Runtime directories
RUN mkdir -p output logs eggs dbs

# Scrapyd configuration
COPY scrapyd.conf /etc/scrapyd/scrapyd.conf

# Entrypoint
COPY entrypoint.sh /entrypoint.sh
RUN chmod +x /entrypoint.sh

# Expose Scrapyd web UI / API port
EXPOSE 6800

ENTRYPOINT ["/entrypoint.sh"]
