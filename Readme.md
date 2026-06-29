# Books Scraper — Enterprise Web Scraping Pipeline

A production-ready Scrapy application that crawls [books.toscrape.com](https://books.toscrape.com), randomly samples 5 categories, picks up to 5 books per category, and exports data to JSON, CSV, XML and SQLite — fully Dockerised and deployed via Scrapyd.

---

## Project Overview

The spider starts at the homepage, discovers all categories dynamically, randomly selects 5 of them, paginates through every page of each selected category, randomly picks up to 5 books, and extracts title, price, availability, product URL, image URL, and category. Data is cleaned through an item pipeline and stored in SQLite alongside three export files.

---

## Features

- Dynamic category and book discovery — nothing hardcoded
- Two-level random sampling: 5 categories → up to 5 books each
- CSS + XPath selectors used throughout
- Item pipeline: whitespace cleaning, price → float, availability → bool
- Exports: JSON, CSV, XML via Scrapy Feed Exports
- SQLite storage via pipeline
- Fully Dockerised with Scrapyd deployment

---

## Tech Stack

| Tool | Version |
|---|---|
| Python | 3.11 |
| Scrapy | 2.11.2 |
| itemadapter | 0.9.0 |
| Scrapyd | 2.5.0 |
| scrapyd-client | 2.0.1 |
| SQLite3 | stdlib |
| Docker | 24+ |
| Docker Compose | v2 |

---

## Folder Structure

```
books_scraper/
├── books_scraper/
│   ├── __init__.py
│   ├── items.py
│   ├── pipelines.py
│   ├── settings.py
│   └── spiders/
│       ├── __init__.py
│       └── books_spider.py
├── tests/
│   └── test_spider_logic.py
├── output/
│   ├── books.json
│   ├── books.csv
│   ├── books.xml
│   └── books.db
├── logs/
│   └── scraper.log
├── Dockerfile
├── docker-compose.yml
├── .dockerignore
├── entrypoint.sh
├── scrapyd.conf
├── scrapy.cfg
└── requirements.txt
```

---

## Architecture Diagram

```
books.toscrape.com
        │
        ▼
  BooksSpider
  ├── parse()
  │     └── CSS: discover all categories → sample 5
  ├── _collect_category_books()
  │     ├── CSS: collect all book URLs across pages
  │     ├── CSS: follow pagination (li.next)
  │     └── random.sample() → pick up to 5 books
  └── _parse_book_detail()
        ├── CSS:   title, price, image URL
        └── XPath: availability text
        │
        ▼
  Item Pipeline
  ├── [100] DataCleaningPipeline
  │     ├── strip whitespace
  │     ├── price → float
  │     └── availability → bool
  └── [200] SQLitePipeline
        └── INSERT INTO books
        │
        ▼
  output/books.json
  output/books.csv
  output/books.xml
  output/books.db
```

---

## Installation Guide

### Prerequisites

- Docker 24+
- Docker Compose v2

No Python installation needed on your host — everything runs inside Docker.

### Clone the project

```bash
git clone https://github.com/sabbirhosen44/Books-Scraper.git books_scraper
cd books_scraper
```

---

## Environment Setup

### Docker (recommended)

```bash
docker compose build
```

### Local (optional)

```bash
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -r requirements.txt
mkdir -p output logs
```

---

## Running the Spider

### Inside Docker

```bash
# Start the container
docker compose up -d

# Run the spider
docker exec -it books_scraper scrapy crawl books
```

### Locally

```bash
scrapy crawl books
```

Output files appear in `output/` and logs in `logs/scraper.log`.

---

## Docker Setup Guide

### Build

```bash
docker compose build
```

### Start

```bash
docker compose up -d
```

### Stop

```bash
docker compose down
```

The `output/` and `logs/` folders are mounted as volumes — files written inside the container appear on your host automatically.

---

## Scrapyd Deployment Guide

Scrapyd starts automatically when the container starts via `entrypoint.sh`.

### Check status

```bash
curl http://localhost:6800/daemonstatus.json
```

### Schedule a spider run

```bash
curl http://localhost:6800/schedule.json \
     -d project=books_scraper \
     -d spider=books
```

### List jobs

```bash
curl http://localhost:6800/listjobs.json?project=books_scraper
```

### Cancel a job

```bash
curl http://localhost:6800/cancel.json \
     -d project=books_scraper \
     -d job=<jobid>
```

### Re-deploy after code changes

```bash
docker compose build
docker compose up -d
docker exec -it books_scraper scrapyd-deploy default -p books_scraper
```

---

## Output Format Description

All four outputs contain identical records.

**books.json**
```json
{
    "title": "A Light in the Attic",
    "price": 51.77,
    "availability": true,
    "product_url": "https://books.toscrape.com/catalogue/...",
    "image_url": "https://books.toscrape.com/media/cache/...",
    "category": "Poetry"
}
```

**books.csv** — comma-separated with header row

**books.xml** — standard Scrapy XML feed

**books.db** — SQLite; query with any SQLite client

```sql
SELECT * FROM books LIMIT 5;
```

---

## Database Configuration

SQLite is used with no external server required. Path is set in `settings.py`:

```python
SQLITE_DB_PATH = "output/books.db"
```

**Schema:**

```sql
CREATE TABLE IF NOT EXISTS books (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    title        TEXT    NOT NULL,
    price        REAL    NOT NULL,
    availability INTEGER NOT NULL,  -- 1 = in stock, 0 = out of stock
    product_url  TEXT    NOT NULL,
    image_url    TEXT    NOT NULL,
    category     TEXT    NOT NULL
);
```

To switch to MongoDB, implement a `MongoPipeline` with the same `open_spider` / `close_spider` / `process_item` interface, add `pymongo` to `requirements.txt`, and update `ITEM_PIPELINES` in `settings.py`.

---

## Design Decisions

**Two-level sampling** — Categories are sampled first in `parse()` so only the selected 5 are crawled. Books are sampled after all pages of a category are visited so every book has equal selection probability regardless of which page it appears on.

**Mutable list via `cb_kwargs`** — A single list is passed across paginated requests for one category, accumulating URLs without any global state.

**Single `_sample_items()` helper** — The same sampling logic applies to both categories and books. One method handles both instead of duplicating code.

**CSS + XPath mix** — CSS is used for class/ID targets (sidebar, thumbnails, pagination, title, price). XPath is used where `normalize-space()` is needed (category names, availability text), which has no CSS equivalent.

**Pipeline priority order (100 → 200)** — Cleaning always runs before storage. The numeric gap leaves room to insert new pipelines without renumbering.

**SQLite over MongoDB** — No external service required, simpler Docker setup, and the pipeline interface is identical — swapping backends is a one-class change.

---

## Known Limitations

- Selectors are coupled to the current site structure — changes to the HTML will require selector updates.
- SQLite does not support concurrent writes — multiple simultaneous Scrapyd jobs will cause locking errors. Use PostgreSQL or MongoDB for parallel production workloads.
- Images are not downloaded — only URLs are stored. Use Scrapy's `ImagesPipeline` if binary files are needed.
- No deduplication middleware — re-running the spider appends new records to the database rather than updating existing ones.
- Random seed is not fixed — each run produces a different sample. Set `random.seed(n)` in the spider's `__init__` for reproducibility.