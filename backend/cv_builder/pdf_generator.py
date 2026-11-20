"""
SmartMatch CV Builder — ReportLab PDF Generator
Supports 3 templates: Classic, Modern, Minimal
"""

import io
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.colors import HexColor, black, white, Color
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table,
    TableStyle, HRFlowable, KeepTogether,
)
from reportlab.lib.enums import TA_LEFT, TA_CENTER, TA_RIGHT, TA_JUSTIFY

# ─────────────────────────────────────────
# Colour Palettes per template
# ─────────────────────────────────────────

PALETTES = {
    'classic': {
        'primary':   HexColor('#1E3A5F'),
        'accent':    HexColor('#2563EB'),
        'text':      HexColor('#1F2937'),
        'muted':     HexColor('#6B7280'),
        'line':      HexColor('#D1D5DB'),
        'bg_header': HexColor('#1E3A5F'),
        'bg_skill':  HexColor('#EFF6FF'),
    },
    'modern': {
        'primary':   HexColor('#7C3AED'),
        'accent':    HexColor('#7C3AED'),
        'text':      HexColor('#111827'),
        'muted':     HexColor('#6B7280'),
        'line':      HexColor('#E5E7EB'),
        'bg_header': HexColor('#7C3AED'),
        'bg_skill':  HexColor('#F5F3FF'),
    },
    'minimal': {
        'primary':   HexColor('#111827'),
        'accent':    HexColor('#374151'),
        'text':      HexColor('#111827'),
        'muted':     HexColor('#6B7280'),
        'line':      HexColor('#E5E7EB'),
        'bg_header': HexColor('#F9FAFB'),
        'bg_skill':  HexColor('#F3F4F6'),
    },
}

PAGE_W, PAGE_H = A4
MARGIN = 1.8 * cm


def _styles(palette: dict) -> dict:
    base = getSampleStyleSheet()

    return {
        'name': ParagraphStyle(
            'name',
            fontSize=22,
            fontName='Helvetica-Bold',
            textColor=white if palette['primary'].hexval() != '#F9FAFB' else palette['text'],
            spaceAfter=2,
            alignment=TA_LEFT,
        ),
        'title_contact': ParagraphStyle(
            'title_contact',
            fontSize=9,
            fontName='Helvetica',
            textColor=white if palette['primary'].hexval() != '#F9FAFB' else palette['muted'],
            spaceAfter=1,
        ),
        'section_heading': ParagraphStyle(
            'section_heading',
            fontSize=11,
            fontName='Helvetica-Bold',
            textColor=palette['primary'],
            spaceBefore=10,
            spaceAfter=4,
        ),
        'job_title': ParagraphStyle(
            'job_title',
            fontSize=10,
            fontName='Helvetica-Bold',
            textColor=palette['text'],
            spaceAfter=1,
        ),
        'company': ParagraphStyle(
            'company',
            fontSize=9,
            fontName='Helvetica',
            textColor=palette['accent'],
            spaceAfter=2,
        ),
        'date': ParagraphStyle(
            'date',
            fontSize=9,
            fontName='Helvetica',
            textColor=palette['muted'],
            alignment=TA_RIGHT,
        ),
        'bullet': ParagraphStyle(
            'bullet',
            fontSize=9,
            fontName='Helvetica',
            textColor=palette['text'],
            leftIndent=12,
            spaceBefore=1,
            spaceAfter=1,
            bulletIndent=4,
        ),
        'body': ParagraphStyle(
            'body',
            fontSize=9,
            fontName='Helvetica',
            textColor=palette['text'],
            spaceAfter=3,
            leading=13,
            alignment=TA_JUSTIFY,
        ),
        'muted': ParagraphStyle(
            'muted',
            fontSize=9,
            fontName='Helvetica',
            textColor=palette['muted'],
            spaceAfter=2,
        ),
        'skill_text': ParagraphStyle(
            'skill_text',
            fontSize=9,
            fontName='Helvetica',
            textColor=palette['text'],
            alignment=TA_CENTER,
        ),
    }


def _header_block(profile: dict, palette: dict, styles: dict) -> list:
    """Top name + contact info block."""
    elements = []

    is_dark_header = palette['primary'].hexval() not in ('#F9FAFB',)

    name_para = Paragraph(profile.get('full_name', 'Your Name'), styles['name'])
    contact_parts = []
    if profile.get('email'):
        contact_parts.append(profile['email'])
    if profile.get('phone'):
        contact_parts.append(profile['phone'])
    if profile.get('location'):
        contact_parts.append(profile['location'])
    if profile.get('linkedin_url'):
        contact_parts.append(profile['linkedin_url'])
    if profile.get('github_url'):
        contact_parts.append(profile['github_url'])

    contact_para = Paragraph('  |  '.join(contact_parts), styles['title_contact'])

    header_data = [[name_para], [contact_para]]

    if is_dark_header:
        bg_color = palette['primary']
        text_color = white
    else:
        bg_color = palette['bg_header']
        text_color = palette['text']

    header_table = Table(
        header_data,
        colWidths=[PAGE_W - 2 * MARGIN],
    )
    header_table.setStyle(TableStyle([
        ('BACKGROUND',    (0, 0), (-1, -1), bg_color),
        ('TOPPADDING',    (0, 0), (-1, -1), 14),
        ('BOTTOMPADDING', (0, -1), (-1, -1), 14),
        ('LEFTPADDING',   (0, 0), (-1, -1), 16),
        ('RIGHTPADDING',  (0, 0), (-1, -1), 16),
        ('ROUNDEDCORNERS', [6]),
    ]))

    elements.append(header_table)
    elements.append(Spacer(1, 10))
    return elements


def _section_line(title: str, palette: dict, styles: dict) -> list:
    elements = []
    elements.append(Paragraph(title.upper(), styles['section_heading']))
    elements.append(HRFlowable(
        width='100%',
        thickness=1,
        color=palette['line'],
        spaceAfter=6,
    ))
    return elements


def _summary_section(profile: dict, palette: dict, styles: dict) -> list:
    summary = profile.get('summary', '').strip()
    if not summary:
        return []
    elements = _section_line('Professional Summary', palette, styles)
    elements.append(Paragraph(summary, styles['body']))
    return elements


def _experience_section(profile: dict, palette: dict, styles: dict) -> list:
    experience = profile.get('experience', [])
    if not experience:
        return []

    elements = _section_line('Work Experience', palette, styles)

    for exp in experience:
        title   = exp.get('title', '')
        company = exp.get('company', '')
        city    = exp.get('city', '')
        start   = exp.get('start_date', '')
        end     = 'Present' if exp.get('is_current') else exp.get('end_date', '')
        bullets = exp.get('bullets', [])

        date_str  = f"{start} — {end}" if start else end
        loc_str   = f"{company}, {city}" if city else company

        row_data = [
            [Paragraph(title, styles['job_title'])],
            [Table(
                [[Paragraph(loc_str, styles['company']), Paragraph(date_str, styles['date'])]],
                colWidths=[(PAGE_W - 2 * MARGIN) * 0.65, (PAGE_W - 2 * MARGIN) * 0.35],
            )],
        ]

        block = [
            Paragraph(title, styles['job_title']),
            Table(
                [[Paragraph(loc_str, styles['company']), Paragraph(date_str, styles['date'])]],
                colWidths=[(PAGE_W - 2 * MARGIN) * 0.65, (PAGE_W - 2 * MARGIN) * 0.35],
                style=TableStyle([
                    ('LEFTPADDING',   (0, 0), (-1, -1), 0),
                    ('RIGHTPADDING',  (0, 0), (-1, -1), 0),
                    ('TOPPADDING',    (0, 0), (-1, -1), 0),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 2),
                ]),
            ),
        ]

        for bullet in bullets:
            if bullet.strip():
                block.append(Paragraph(f"• {bullet.strip()}", styles['bullet']))

        block.append(Spacer(1, 6))
        elements.append(KeepTogether(block))

    return elements


def _education_section(profile: dict, palette: dict, styles: dict) -> list:
    education = profile.get('education', [])
    if not education:
        return []

    elements = _section_line('Education', palette, styles)

    for edu in education:
        degree      = edu.get('degree', '')
        institution = edu.get('institution', '')
        city        = edu.get('city', '')
        year_start  = edu.get('year_start', '')
        year_end    = edu.get('year_end', '')
        cgpa        = edu.get('cgpa', '')

        date_str = f"{year_start} — {year_end}" if year_start else year_end
        loc_str  = f"{institution}, {city}" if city else institution
        sub_text = f"CGPA: {cgpa}" if cgpa else ''

        block = [
            Table(
                [[Paragraph(degree, styles['job_title']), Paragraph(date_str, styles['date'])]],
                colWidths=[(PAGE_W - 2 * MARGIN) * 0.65, (PAGE_W - 2 * MARGIN) * 0.35],
                style=TableStyle([
                    ('LEFTPADDING',   (0, 0), (-1, -1), 0),
                    ('RIGHTPADDING',  (0, 0), (-1, -1), 0),
                    ('TOPPADDING',    (0, 0), (-1, -1), 0),
                    ('BOTTOMPADDING', (0, 0), (-1, -1), 1),
                ]),
            ),
            Paragraph(loc_str, styles['company']),
        ]
        if sub_text:
            block.append(Paragraph(sub_text, styles['muted']))
        block.append(Spacer(1, 6))
        elements.append(KeepTogether(block))

    return elements


def _skills_section(profile: dict, palette: dict, styles: dict) -> list:
    skills = profile.get('skills', [])
    if not skills:
        return []

    elements = _section_line('Skills', palette, styles)

    # Render as pill tags in a flowing table (4 per row)
    per_row = 4
    skill_cells = []
    for skill in skills:
        cell = Table(
            [[Paragraph(skill, styles['skill_text'])]],
            colWidths=[(PAGE_W - 2 * MARGIN) / per_row - 4],
        )
        cell.setStyle(TableStyle([
            ('BACKGROUND',    (0, 0), (-1, -1), palette['bg_skill']),
            ('TOPPADDING',    (0, 0), (-1, -1), 4),
            ('BOTTOMPADDING', (0, 0), (-1, -1), 4),
            ('LEFTPADDING',   (0, 0), (-1, -1), 6),
            ('RIGHTPADDING',  (0, 0), (-1, -1), 6),
            ('ROUNDEDCORNERS', [4]),
        ]))
        skill_cells.append(cell)

    # Pad to fill last row
    while len(skill_cells) % per_row != 0:
        skill_cells.append(Spacer(1, 1))

    rows = [skill_cells[i:i + per_row] for i in range(0, len(skill_cells), per_row)]
    col_w = (PAGE_W - 2 * MARGIN) / per_row

    grid = Table(rows, colWidths=[col_w] * per_row)
    grid.setStyle(TableStyle([
        ('LEFTPADDING',   (0, 0), (-1, -1), 2),
        ('RIGHTPADDING',  (0, 0), (-1, -1), 2),
        ('TOPPADDING',    (0, 0), (-1, -1), 3),
        ('BOTTOMPADDING', (0, 0), (-1, -1), 3),
    ]))

    elements.append(grid)
    elements.append(Spacer(1, 4))
    return elements


def _projects_section(profile: dict, palette: dict, styles: dict) -> list:
    projects = profile.get('projects', [])
    if not projects:
        return []

    elements = _section_line('Projects', palette, styles)

    for proj in projects:
        name       = proj.get('name', '')
        tech       = proj.get('tech_stack', '')
        desc       = proj.get('description', '')
        github_url = proj.get('github_url', '')

        block = [Paragraph(name, styles['job_title'])]
        if tech:
            block.append(Paragraph(f"Tech: {tech}", styles['company']))
        if desc:
            block.append(Paragraph(desc, styles['body']))
        if github_url:
            block.append(Paragraph(f"GitHub: {github_url}", styles['muted']))
        block.append(Spacer(1, 6))
        elements.append(KeepTogether(block))

    return elements


def _certifications_section(profile: dict, palette: dict, styles: dict) -> list:
    certs = profile.get('certifications', [])
    if not certs:
        return []

    elements = _section_line('Certifications', palette, styles)
    for cert in certs:
        name     = cert.get('name', '')
        platform = cert.get('platform', '')
        year     = cert.get('year', '')
        line = f"{name}"
        if platform:
            line += f" — {platform}"
        if year:
            line += f" ({year})"
        elements.append(Paragraph(f"• {line}", styles['bullet']))
    elements.append(Spacer(1, 4))
    return elements


def generate_pdf(profile: dict, template: str = 'classic') -> bytes:
    """
    Generate a PDF resume from profile data.

    Args:
        profile: dict with keys matching CVProfile fields
        template: 'classic' | 'modern' | 'minimal'

    Returns:
        bytes: PDF binary content
    """
    palette = PALETTES.get(template, PALETTES['classic'])
    styles  = _styles(palette)

    buffer = io.BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        leftMargin=MARGIN,
        rightMargin=MARGIN,
        topMargin=MARGIN,
        bottomMargin=MARGIN,
        title=f"{profile.get('full_name', 'Resume')} — CV",
    )

    story = []
    story += _header_block(profile, palette, styles)
    story += _summary_section(profile, palette, styles)
    story += _experience_section(profile, palette, styles)
    story += _education_section(profile, palette, styles)
    story += _skills_section(profile, palette, styles)
    story += _projects_section(profile, palette, styles)
    story += _certifications_section(profile, palette, styles)

    doc.build(story)
    return buffer.getvalue()