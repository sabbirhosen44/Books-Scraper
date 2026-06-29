#!/bin/bash
set -e

mkdir -p /app/output /app/logs /app/eggs /app/dbs

echo "==> Starting Scrapyd..."
scrapyd &
SCRAPYD_PID=$!

echo "==> Waiting for Scrapyd to be ready..."
for i in $(seq 1 60); do
    if curl -sf http://localhost:6800/daemonstatus.json > /dev/null 2>&1; then
        echo "==> Scrapyd is ready."
        break
    fi
    echo "    waiting... ($i/60)"
    sleep 2
done

echo "==> Deploying project egg..."
cd /app
scrapyd-deploy default -p books_scraper 2>&1 || echo "==> Deploy warning (ok on first run)"

echo ""
echo "============================================================"
echo "  Scrapyd running at http://0.0.0.0:6800"
echo "  Run spider:"
echo "  docker exec -it books_scraper scrapy crawl books"
echo "  OR via API:"
echo "  curl http://localhost:6800/schedule.json -d project=books_scraper -d spider=books"
echo "============================================================"

wait $SCRAPYD_PID