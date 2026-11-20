BOT_NAME    = 'SmartMatch Job Scraper (Academic Research - COMSATS University)'
SPIDER_MODULES  = ['job_scrapers.spiders']
NEWSPIDER_MODULE = 'job_scrapers.spiders'

# Respect robots.txt
ROBOTSTXT_OBEY = True

# Respectful crawling — do not overload servers
DOWNLOAD_DELAY = 3
RANDOMIZE_DOWNLOAD_DELAY = True
CONCURRENT_REQUESTS = 1
CONCURRENT_REQUESTS_PER_DOMAIN = 1

# User agent
USER_AGENT = (
    'SmartMatch-Academic-Bot/1.0 '
    '(COMSATS University Islamabad, FYP Research; '
    'contact: admin@smartmatch.pk)'
)

# Retry settings
RETRY_TIMES = 2
RETRY_HTTP_CODES = [500, 502, 503, 504, 522, 524, 408, 429]

# Output settings
FEEDS = {
    'scraped_jobs.json': {
        'format': 'json',
        'encoding': 'utf8',
        'overwrite': True,
    }
}

# Disable cookies (prevents tracking)
COOKIES_ENABLED = False

# Default request headers
DEFAULT_REQUEST_HEADERS = {
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'en',
}

LOG_LEVEL = 'INFO'