import scrapy


class JobItem(scrapy.Item):
    title       = scrapy.Field()
    company     = scrapy.Field()
    location    = scrapy.Field()
    job_type    = scrapy.Field()
    description = scrapy.Field()
    required_skills = scrapy.Field()
    salary_range    = scrapy.Field()
    experience_level = scrapy.Field()
    source      = scrapy.Field()
    external_url = scrapy.Field()
    external_id  = scrapy.Field()