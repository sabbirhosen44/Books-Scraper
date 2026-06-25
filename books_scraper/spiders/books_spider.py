import scrapy
import logging
from typing import Generator
from urllib.parse import urljoin

logger = logging.getLogger(__name__)

class BooksSpider(scrapy.Spider):
    name = "books"
    allowed_domains = ["books.toscrape.com"]
    start_urls      = ["https://books.toscrape.com/index.html"]
    
    
    def parse(self,response) -> Generator:
        category_links = response.css("ul.nav.nav-list > li > ul > li > a")
        
        if not category_links:
            logger.error("No category links found on homepage -> please check the selector.")
            return
        
        logger.info("Discovered %d categories.", len(category_links))
        
        
        for link in category_links:
            category_url = link.css("::attr(href)").get()
            
            category_name = link.xpath("normalize-space(text())").get()
            
            if category_url:
                full_url = urljoin(response.url, category_url)
                logger.debug(
                    "Queuing category: %s → %s", category_name, full_url
                )
                yield scrapy.Request(
                    url=full_url,
                    callback=self._collect_category_books,
                    cb_kwargs={
                        "category_name": category_name,
                        "book_urls": [],
                    },
                )

    def _collect_category_books(self, response, category_name,book_urls: list,):
        self.logger.info(f"Processing category: {category_name}")
        pass