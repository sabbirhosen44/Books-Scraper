import scrapy
import logging
import random
from typing import Generator, Iterable
from urllib.parse import urljoin


from books_scraper.items import BooksScraperItem

logger = logging.getLogger(__name__)

CATEGORY_SAMPLE: int = 5
BOOK_SAMPLE: int = 5


class BooksSpider(scrapy.Spider):
    name            = "books"
    allowed_domains = ["books.toscrape.com"]
    start_urls      = ["https://books.toscrape.com/index.html"]

    def parse(self, response) -> Generator:
        all_category_links = response.css("ul.nav.nav-list > li > ul > li > a")

        if not all_category_links:
            logger.error("No category links found on homepage.")
            return

        all_categories = []
        for link in all_category_links:
            href = link.css("::attr(href)").get()
            name = link.xpath("normalize-space(text())").get()
            if href and name:
                all_categories.append((name, urljoin(response.url, href)))

        logger.info("Discovered %d categories.", len(all_categories))

        sampled_categories = self._sample_items(all_categories, CATEGORY_SAMPLE, "categories")

        logger.info("Sampled categories: %s", [name for name, _ in sampled_categories])

        for category_name, category_url in sampled_categories:
            yield scrapy.Request(
                url=category_url,
                callback=self._collect_category_books,
                cb_kwargs={
                    "category_name": category_name,
                    "book_urls": [],
                },
            )

    def _collect_category_books(self, response, category_name: str, book_urls: list) -> Generator:
        page_links = response.css("article.product_pod h3 a::attr(href)").getall()

        for href in page_links:
            book_urls.append(urljoin(response.url, href))

        next_href = response.css("li.next a::attr(href)").get()

        if next_href:
            yield scrapy.Request(
                url=urljoin(response.url, next_href),
                callback=self._collect_category_books,
                cb_kwargs={
                    "category_name": category_name,
                    "book_urls": book_urls,
                },
            )
        else:
            logger.info("[%s] Total books: %d. Sampling %d.", category_name, len(book_urls), BOOK_SAMPLE)

            sampled_urls = self._sample_items(book_urls, BOOK_SAMPLE, f"books in [{category_name}]")

            for url in sampled_urls:
                yield scrapy.Request(
                    url=url,
                    callback=self._parse_book_detail,
                    cb_kwargs={"category_name": category_name},
                )

    def _parse_book_detail(self, response, category_name: str) -> Iterable[BooksScraperItem]:
        item = BooksScraperItem()

        item["title"]        = response.css("div.product_main h1::text").get(default="").strip()
        item["price"]        = response.css("p.price_color::text").get(default="").strip()
        item["availability"] = response.xpath("normalize-space(//p[contains(@class,'availability')])").get(default="").strip()
        item["product_url"]  = response.url
        item["image_url"]    = urljoin(response.url, response.css("div#product_gallery img").xpath("@src").get(default=""))
        item["category"]     = category_name

        yield item

    @staticmethod
    def _sample_items(items: list, sample_size: int, label: str) -> list:
        if len(items) <= sample_size:
            logger.warning("Sampling %s: only %d available (requested %d). Using all.", label, len(items), sample_size)
            return items

        return random.sample(items, sample_size)