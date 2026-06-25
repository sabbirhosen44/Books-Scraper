import os

LOG_DIR = "logs"
OUTPUT_DIR = "output"

for directory in [LOG_DIR, OUTPUT_DIR]:
    if not os.path.exists(directory):
        os.makedirs(directory)

BOT_NAME = "books_scraper"

SPIDER_MODULES = ["books_scraper.spiders"]
NEWSPIDER_MODULE = "books_scraper.spiders"


ROBOTSTXT_OBEY = False

USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/124.0.0.0 Safari/537.36"
)

CONCURRENT_REQUESTS      = 8      
DOWNLOAD_DELAY           = 0.5
RANDOMIZE_DOWNLOAD_DELAY = True

ITEM_PIPELINES = {
    "books_scraper.pipelines.DataCleaningPipeline": 100,
    "books_scraper.pipelines.SQLitePipeline":       200,
}



SQLITE_DB_PATH = os.path.join("output", "books.db")


FEEDS = {
    "output/books.json": {
        "format":   "json",
        "encoding": "utf8",
        "indent":   4,
        "overwrite": True,
    },
    "output/books.csv": {
        "format":   "csv",
        "encoding": "utf8",
        "overwrite": True,
    },
    "output/books.xml": {
        "format":   "xml",
        "encoding": "utf8",
        "overwrite": True,
    },
}


LOG_LEVEL  = "INFO"
LOG_FILE   = os.path.join("logs", "scraper.log")
LOG_STDOUT = False


TELNETCONSOLE_ENABLED = False

DEFAULT_REQUEST_HEADERS = {
    "Accept":          "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
    "Accept-Language": "en",
}

REQUEST_FINGERPRINTER_IMPLEMENTATION = "2.7"
TWISTED_REACTOR  = "twisted.internet.asyncioreactor.AsyncioSelectorReactor"
FEED_EXPORT_ENCODING = "utf-8"