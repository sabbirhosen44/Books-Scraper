"""
Scrapy Item definitions for the Books scraper.

Defines the data structure for scraped book records.
"""

import scrapy


class BooksScraperItem(scrapy.Item):
    title = scrapy.Field()
    price = scrapy.Field()
    availabililty = scrapy.Field()
    product_url = scrapy.Field()
    image_url = scrapy.Field()
    category = scrapy.Field()
