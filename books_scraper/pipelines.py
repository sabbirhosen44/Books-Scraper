import re
import logging
import sqlite3
from itemadapter import ItemAdapter


logger = logging.getLogger(__name__)

class DataCleaningPipeline:
    _CURRENCY_RE = re.compile(r"[^\d.]")
    
    
    def process_item(self, item, spider):
        
        adapter = ItemAdapter(item)
        
        for field_name in adapter.field_names():
            value = adapter.get(field_name)
            if isinstance(value, str):
                adapter[field_name] = " ".join(value.split())
                
        raw_price = adapter.get("price", "0")
        cleaned_price = self._CURRENCY_RE.sub("", raw_price)
        try:
            adapter["price"] = float(cleaned_price)
        except ValueError:
            logger.warning(
                "Could not convert price %r to float for item %r – defaulting to 0.0",
                raw_price,
                adapter.get("title"),
            )
            adapter["price"] = 0.0
        
        raw_avail = adapter.get("availability", "")
        adapter["availability"] = raw_avail.strip().lower() == "in stock"

        return item


class SQLitePipeline:
    def __init__(self, db_path: str):
        self.db_path   = db_path
        self.connection = None
        self.cursor     = None
    
    @classmethod
    def from_crawler(cls, crawler):
        db_path = crawler.settings.get("SQLITE_DB_PATH", "output/books.db")
        return cls(db_path=db_path)
    
    def open_spider(self, spider):
        logger.info("SQLitePipeline: opening database at %s", self.db_path)
        self.connection = sqlite3.connect(self.db_path)
        self.cursor     = self.connection.cursor()
        self._create_table()
    
    def close_spider(self, spider):
        if self.connection:
            self.connection.commit()
            self.connection.close()
            logger.info("SQLitePipeline: database closed.")
            
    def process_item(self, item, spider):
        adapter = ItemAdapter(item)
        self.cursor.execute("""
            INSERT INTO books (title, price, availability, product_url, image_url, category)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                adapter["title"],
                adapter["price"],
                int(adapter["availability"]),
                adapter["product_url"],
                adapter["image_url"],
                adapter["category"],
            ),
        )
        self.connection.commit()
        return item
    
    def _create_table(self):
        self.cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS books (
                id           INTEGER PRIMARY KEY AUTOINCREMENT,
                title        TEXT    NOT NULL,
                price        REAL    NOT NULL,
                availability INTEGER NOT NULL,
                product_url  TEXT    NOT NULL,
                image_url    TEXT    NOT NULL,
                category     TEXT    NOT NULL
            )
            """
        )
        self.connection.commit()
        logger.info("SQLitePipeline: 'books' table ready.")