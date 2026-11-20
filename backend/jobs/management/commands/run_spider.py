import subprocess
import sys
import os
import json
from django.core.management.base import BaseCommand
from jobs.models import JobListing


class Command(BaseCommand):
    help = 'Run a Scrapy spider and import results into the database'

    def add_arguments(self, parser):
        parser.add_argument('spider', choices=['rozee', 'mustakbil', 'all'], default='all', nargs='?')
        parser.add_argument('--limit', type=int, default=50, help='Max jobs to import per spider')

    def handle(self, *args, **options):
        spider_name = options['spider']
        limit       = options['limit']
        spiders     = ['rozee', 'mustakbil'] if spider_name == 'all' else [spider_name]

        for spider in spiders:
            self.stdout.write(f'Running {spider} spider...')
            self.run_spider(spider, limit)

    def run_spider(self, spider_name: str, limit: int):
        scrapers_dir = os.path.join(
            os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))),
            'job_scrapers',
        )
        output_file = os.path.join(scrapers_dir, f'{spider_name}_output.json')

        # Remove old output
        if os.path.exists(output_file):
            os.remove(output_file)

        # Run Scrapy spider
        try:
            result = subprocess.run(
                [sys.executable, '-m', 'scrapy', 'crawl', spider_name, '-o', output_file, '-s', 'LOG_LEVEL=WARNING'],
                cwd=scrapers_dir,
                capture_output=True,
                text=True,
                timeout=300,  # 5 minute timeout
            )
            self.stdout.write(f'Spider stdout: {result.stdout[-500:] if result.stdout else "none"}')
            if result.returncode != 0:
                self.stdout.write(self.style.WARNING(f'Spider exited with code {result.returncode}'))
        except subprocess.TimeoutExpired:
            self.stdout.write(self.style.WARNING(f'{spider_name} spider timed out after 5 minutes'))
            return
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Spider error: {e}'))
            return

        # Load results
        if not os.path.exists(output_file):
            self.stdout.write(self.style.WARNING(f'No output file found for {spider_name}'))
            return

        try:
            with open(output_file, 'r', encoding='utf-8') as f:
                jobs = json.load(f)
        except Exception as e:
            self.stdout.write(self.style.WARNING(f'Could not parse output: {e}'))
            return

        # Import into DB
        imported = 0
        skipped  = 0
        for job_data in jobs[:limit]:
            ext_id = job_data.get('external_id', '')
            if not ext_id:
                continue

            if JobListing.objects.filter(external_id=ext_id).exists():
                skipped += 1
                continue

            try:
                JobListing.objects.create(
                    title=job_data.get('title', ''),
                    company=job_data.get('company', ''),
                    location=job_data.get('location', 'Pakistan'),
                    job_type=job_data.get('job_type', 'full_time'),
                    experience_level=job_data.get('experience_level', 'entry'),
                    description=job_data.get('description', ''),
                    required_skills=job_data.get('required_skills', []),
                    salary_range=job_data.get('salary_range', ''),
                    source=job_data.get('source', spider_name),
                    external_url=job_data.get('external_url', ''),
                    external_id=ext_id,
                    status='pending',
                )
                imported += 1
            except Exception as e:
                self.stdout.write(self.style.WARNING(f'Import error: {e}'))

        self.stdout.write(self.style.SUCCESS(
            f'{spider_name}: {imported} imported, {skipped} skipped (duplicates)'
        ))