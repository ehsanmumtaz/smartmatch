import scrapy
import hashlib
from job_scrapers.items import JobItem


class MustakbilSpider(scrapy.Spider):
    name            = 'mustakbil'
    allowed_domains = ['mustakbil.com']
    start_urls = [
        'https://mustakbil.com/jobs/?q=python',
        'https://mustakbil.com/jobs/?q=software+engineer',
        'https://mustakbil.com/jobs/?q=react',
        'https://mustakbil.com/jobs/?q=machine+learning',
        'https://mustakbil.com/jobs/?q=android',
        'https://mustakbil.com/jobs/?q=flutter',
        'https://mustakbil.com/jobs/?q=devops',
    ]

    SKILL_KEYWORDS = [
        'Python', 'Django', 'JavaScript', 'TypeScript', 'React', 'Node.js',
        'Java', 'C++', 'PHP', 'MySQL', 'PostgreSQL', 'MongoDB', 'Docker',
        'AWS', 'Git', 'Linux', 'Machine Learning', 'TensorFlow', 'Flutter',
        'Kotlin', 'Android', 'REST APIs', 'Agile', 'HTML', 'CSS',
    ]

    def parse(self, response):
        job_links = response.css(
            'a[href*="/jobs/"]::attr(href), .job-title a::attr(href)'
        ).getall()

        for link in set(job_links):
            if link and '/jobs/' in link and link != '/jobs/':
                yield response.follow(link, self.parse_job)

        next_page = response.css('a[rel="next"]::attr(href), .pagination .next::attr(href)').get()
        if next_page:
            yield response.follow(next_page, self.parse)

    def parse_job(self, response):
        title = response.css('h1::text, .job-title::text').get('').strip()
        if not title or len(title) < 5:
            return

        company  = response.css('.company-name::text, .employer-name::text').get('Company').strip()
        location = response.css('.location::text, .job-location::text').get('Pakistan').strip()
        description = ' '.join(response.css('.job-description *::text, .description *::text').getall()).strip()

        if len(description) < 50:
            return

        skills    = [s for s in self.SKILL_KEYWORDS if s.lower() in description.lower()]
        exp_level = 'senior' if any(kw in description.lower() for kw in ['senior', '5+', 'lead']) else 'entry'
        external_id = hashlib.md5(f"mustakbil_{response.url}".encode()).hexdigest()[:20]

        yield JobItem(
            title=title,
            company=company,
            location=location or 'Pakistan',
            job_type='full_time',
            description=description[:5000],
            required_skills=skills[:12],
            salary_range='',
            experience_level=exp_level,
            source='mustakbil',
            external_url=response.url,
            external_id=external_id,
        )