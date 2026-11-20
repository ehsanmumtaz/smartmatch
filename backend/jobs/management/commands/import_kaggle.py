import os
import csv
import hashlib
import re
from django.core.management.base import BaseCommand
from jobs.models import JobListing


SKILL_KEYWORDS = [
    'Python', 'Django', 'Flask', 'FastAPI', 'JavaScript', 'TypeScript',
    'React', 'Vue', 'Angular', 'Node.js', 'Java', 'Spring', 'C++', 'C#',
    'PHP', 'Laravel', 'MySQL', 'PostgreSQL', 'MongoDB', 'Redis', 'SQLite',
    'Docker', 'Kubernetes', 'AWS', 'Azure', 'GCP', 'Git', 'Linux', 'Bash',
    'Machine Learning', 'Deep Learning', 'TensorFlow', 'PyTorch', 'Scikit-learn',
    'Pandas', 'NumPy', 'NLP', 'Computer Vision', 'Data Science', 'Tableau',
    'Power BI', 'REST API', 'GraphQL', 'Microservices', 'CI/CD', 'Agile',
    'Scrum', 'Flutter', 'Dart', 'Kotlin', 'Android', 'iOS', 'Swift',
    'React Native', 'Figma', 'HTML', 'CSS', 'Tailwind', 'Bootstrap',
    'Selenium', 'Pytest', 'Jest', 'Terraform', 'Ansible', 'DevOps',
]


def extract_skills(text: str) -> list:
    text_lower = text.lower()
    return [s for s in SKILL_KEYWORDS if s.lower() in text_lower][:15]


def infer_experience_level(text: str) -> str:
    text_lower = text.lower()
    if any(kw in text_lower for kw in ['senior', 'lead', 'principal', 'staff', '5+ years', '7+ years', '8+ years', '10+']):
        return 'senior'
    if any(kw in text_lower for kw in ['mid-level', 'mid level', 'intermediate', '3 years', '3+ years', '2-4 years']):
        return 'mid'
    if any(kw in text_lower for kw in ['lead', 'architect', 'director', 'vp of', 'head of']):
        return 'lead'
    return 'entry'


def infer_job_type(text: str) -> str:
    text_lower = text.lower()
    if 'remote' in text_lower or 'work from home' in text_lower:
        return 'remote'
    if 'hybrid' in text_lower:
        return 'hybrid'
    if 'part-time' in text_lower or 'part time' in text_lower:
        return 'part_time'
    if 'contract' in text_lower or 'freelance' in text_lower:
        return 'contract'
    if 'intern' in text_lower:
        return 'internship'
    return 'full_time'


class Command(BaseCommand):
    help = 'Import IT jobs from Kaggle LinkedIn dataset CSV'

    def add_arguments(self, parser):
        parser.add_argument(
            '--file',
            type=str,
            default='data/linkedin_jobs.csv',
            help='Path to CSV file relative to backend/',
        )
        parser.add_argument('--limit',   type=int, default=500,   help='Max jobs to import')
        parser.add_argument('--it-only', action='store_true',       help='Only import IT/tech jobs')
        parser.add_argument('--clear',   action='store_true',       help='Delete existing Kaggle jobs first')

    IT_KEYWORDS = [
        'software', 'developer', 'engineer', 'data', 'machine learning',
        'python', 'java', 'javascript', 'react', 'django', 'backend',
        'frontend', 'full stack', 'fullstack', 'cloud', 'devops',
        'android', 'ios', 'mobile', 'cybersecurity', 'database',
        'qa', 'testing', 'ai', 'artificial intelligence', 'analyst',
        'architect', 'blockchain', 'flutter', 'kotlin', 'scala',
    ]

    def is_it_job(self, title: str, description: str) -> bool:
        combined = (title + ' ' + description[:200]).lower()
        return any(kw in combined for kw in self.IT_KEYWORDS)

    def handle(self, *args, **options):
        base_dir  = os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
        file_path = os.path.join(base_dir, options['file'])
        limit     = options['limit']
        it_only   = options['it_only']

        if not os.path.exists(file_path):
            self.stdout.write(self.style.ERROR(
                f'File not found: {file_path}\n'
                f'Download from: https://www.kaggle.com/datasets/arshkon/linkedin-job-postings\n'
                f'Place postings.csv in backend/data/linkedin_jobs.csv'
            ))
            return

        if options['clear']:
            deleted = JobListing.objects.filter(source='kaggle').delete()
            self.stdout.write(f'Cleared {deleted[0]} existing Kaggle jobs.')

        imported = 0
        skipped  = 0
        filtered = 0

        self.stdout.write(f'Reading from: {file_path}')

        with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
            reader = csv.DictReader(f)

            for row in reader:
                if imported >= limit:
                    break

                title       = (row.get('title') or row.get('job_title') or row.get('Title') or '').strip()
                company     = (row.get('company_name') or row.get('company') or row.get('Company') or '').strip()
                location    = (row.get('location') or row.get('Location') or 'United States').strip()
                description = (row.get('description') or row.get('Description') or '').strip()

                if not title or len(title) < 5:
                    skipped += 1
                    continue

                if len(description) < 80:
                    skipped += 1
                    continue

                if it_only and not self.is_it_job(title, description):
                    filtered += 1
                    continue

                skills       = extract_skills(description + ' ' + title)
                exp_level    = infer_experience_level(description)
                job_type_val = infer_job_type(description)

                # Clean location for display
                if ',' in location:
                    parts    = [p.strip() for p in location.split(',')]
                    location = ', '.join(parts[:2])

                external_id = hashlib.md5(
                    f"kaggle_{title}_{company}_{location}".encode()
                ).hexdigest()[:20]

                if JobListing.objects.filter(external_id=external_id).exists():
                    skipped += 1
                    continue

                try:
                    JobListing.objects.create(
                        title=title[:200],
                        company=company[:200],
                        location=location[:200],
                        job_type=job_type_val,
                        experience_level=exp_level,
                        description=description[:8000],
                        required_skills=skills,
                        source='kaggle',
                        external_id=external_id,
                        status='pending',
                        embedding_status='pending',
                    )
                    imported += 1

                    if imported % 100 == 0:
                        self.stdout.write(f'  Imported {imported} jobs...')

                except Exception as e:
                    self.stdout.write(self.style.WARNING(f'Row error: {e}'))
                    skipped += 1

        self.stdout.write(self.style.SUCCESS(
            f'\nKaggle import complete!\n'
            f'  Imported:  {imported}\n'
            f'  Skipped:   {skipped} (duplicates/short)\n'
            f'  Filtered:  {filtered} (non-IT)\n'
        ))

        if imported > 0:
            self.stdout.write(
                'Run this to pre-compute embeddings for all imported jobs:\n'
                '  python manage.py shell -c "from jobs.tasks import compute_pending_embeddings; compute_pending_embeddings()"'
            )