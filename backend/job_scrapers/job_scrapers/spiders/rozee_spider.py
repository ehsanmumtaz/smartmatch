import scrapy
import hashlib
import re
from job_scrapers.items import JobItem


class RozeeSpider(scrapy.Spider):
    name         = 'rozee'
    allowed_domains = ['rozee.pk']
    start_urls   = [
        'https://www.rozee.pk/job/jsearch/q/python',
        'https://www.rozee.pk/job/jsearch/q/django',
        'https://www.rozee.pk/job/jsearch/q/react+developer',
        'https://www.rozee.pk/job/jsearch/q/machine+learning',
        'https://www.rozee.pk/job/jsearch/q/node+js',
        'https://www.rozee.pk/job/jsearch/q/java+developer',
        'https://www.rozee.pk/job/jsearch/q/flutter',
        'https://www.rozee.pk/job/jsearch/q/data+science',
        'https://www.rozee.pk/job/jsearch/q/devops',
        'https://www.rozee.pk/job/jsearch/q/android+developer',
    ]

    LOCATION_MAP = {
        'karachi':    'Karachi, Pakistan',
        'lahore':     'Lahore, Pakistan',
        'islamabad':  'Islamabad, Pakistan',
        'rawalpindi': 'Rawalpindi, Pakistan',
        'peshawar':   'Peshawar, Pakistan',
        'quetta':     'Quetta, Pakistan',
        'faisalabad': 'Faisalabad, Pakistan',
        'multan':     'Multan, Pakistan',
        'remote':     'Remote, Pakistan',
    }

    SKILL_KEYWORDS = [
        'Python', 'Django', 'Flask', 'FastAPI', 'JavaScript', 'TypeScript',
        'React', 'Vue.js', 'Angular', 'Node.js', 'Java', 'Spring Boot',
        'C++', 'C#', 'PHP', 'Laravel', 'MySQL', 'PostgreSQL', 'MongoDB',
        'Redis', 'Docker', 'Kubernetes', 'AWS', 'Azure', 'Git', 'Linux',
        'Machine Learning', 'Deep Learning', 'TensorFlow', 'PyTorch',
        'Pandas', 'NumPy', 'REST APIs', 'GraphQL', 'React Native',
        'Flutter', 'Kotlin', 'Android', 'iOS', 'Swift', 'Agile', 'Scrum',
        'DevOps', 'CI/CD', 'Terraform', 'Selenium', 'Pytest', 'Figma',
        'HTML', 'CSS', 'Tailwind', 'Bootstrap', 'Data Science', 'NLP',
    ]

    def parse(self, response):
        # Extract job listing links
        job_links = response.css('a.job-title::attr(href), a[href*="/job/"]::attr(href)').getall()

        for link in job_links[:20]:
            if link and '/job/' in link:
                full_url = response.urljoin(link)
                yield scrapy.Request(full_url, callback=self.parse_job)

        # Follow next page
        next_page = response.css('a.next::attr(href), li.next a::attr(href)').get()
        if next_page:
            yield response.follow(next_page, self.parse)

    def parse_job(self, response):
        title = (
            response.css('h1.job-title::text, h1[itemprop="title"]::text, .job-name::text').get('').strip()
            or response.css('title::text').get('').replace(' | Rozee.pk', '').strip()
        )

        if not title or len(title) < 5:
            return

        company = response.css(
            '.company-name::text, [itemprop="hiringOrganization"] [itemprop="name"]::text, .emp-name::text'
        ).get('').strip()

        location_raw = response.css(
            '.location::text, [itemprop="jobLocation"]::text, .job-location::text'
        ).get('').strip().lower()

        location = 'Pakistan'
        for key, val in self.LOCATION_MAP.items():
            if key in location_raw:
                location = val
                break

        description = ' '.join(response.css(
            '.job-description *::text, [itemprop="description"] *::text, .desc *::text'
        ).getall()).strip()

        if len(description) < 50:
            return

        # Extract skills from description
        skills = []
        desc_lower = description.lower()
        for skill in self.SKILL_KEYWORDS:
            if skill.lower() in desc_lower:
                skills.append(skill)

        # Experience level inference
        exp_level = 'entry'
        if any(kw in desc_lower for kw in ['senior', 'lead', 'principal', '5+ years', '7+ years']):
            exp_level = 'senior'
        elif any(kw in desc_lower for kw in ['mid', 'intermediate', '2-4 years', '3 years', '2 years']):
            exp_level = 'mid'

        # Job type
        job_type = 'full_time'
        if 'remote' in desc_lower or 'work from home' in desc_lower:
            job_type = 'remote'
        elif 'part-time' in desc_lower or 'part time' in desc_lower:
            job_type = 'part_time'
        elif 'contract' in desc_lower or 'freelance' in desc_lower:
            job_type = 'contract'
        elif 'intern' in desc_lower:
            job_type = 'internship'

        # Unique external ID
        external_id = hashlib.md5(f"rozee_{response.url}".encode()).hexdigest()[:20]

        salary_raw = response.css(
            '.salary::text, [itemprop="baseSalary"]::text, .pay::text'
        ).get('').strip()

        item = JobItem(
            title=title,
            company=company or 'Company on Rozee.pk',
            location=location,
            job_type=job_type,
            description=description[:5000],
            required_skills=skills[:15],
            salary_range=salary_raw or '',
            experience_level=exp_level,
            source='rozee',
            external_url=response.url,
            external_id=external_id,
        )
        yield item