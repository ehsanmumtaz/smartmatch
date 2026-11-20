from django.core.mail import send_mail, EmailMultiAlternatives
from django.core import signing
from django.conf import settings
from .email_templates import (
    verification_email_html,
    welcome_email_html,
    password_reset_email_html,
    application_received_email_html,
    status_changed_email_html,
    resume_processed_email_html,
)


# ─────────────────────────────────────────
# TOKEN HELPERS
# ─────────────────────────────────────────

def generate_verification_token(user_id: int) -> str:
    signer = signing.TimestampSigner(salt=settings.EMAIL_VERIFICATION_SALT)
    return signer.sign(str(user_id))


def verify_verification_token(token: str) -> int | None:
    signer  = signing.TimestampSigner(salt=settings.EMAIL_VERIFICATION_SALT)
    max_age = settings.TOKEN_EXPIRY_HOURS * 3600
    try:
        user_id = signer.unsign(token, max_age=max_age)
        return int(user_id)
    except (signing.SignatureExpired, signing.BadSignature, ValueError):
        return None


def generate_password_reset_token(user_id: int) -> str:
    signer = signing.TimestampSigner(salt=settings.PASSWORD_RESET_SALT)
    return signer.sign(str(user_id))


def verify_password_reset_token(token: str) -> int | None:
    signer = signing.TimestampSigner(salt=settings.PASSWORD_RESET_SALT)
    try:
        user_id = signer.unsign(token, max_age=3600)
        return int(user_id)
    except (signing.SignatureExpired, signing.BadSignature, ValueError):
        return None


# ─────────────────────────────────────────
# EMAIL SENDER HELPER
# ─────────────────────────────────────────

def send_html_email(subject: str, html_content: str, recipient: str, plain_text: str = '') -> bool:
    """
    Send an HTML email with plain text fallback.
    Returns True if sent successfully, False if failed.
    """
    try:
        msg = EmailMultiAlternatives(
            subject=subject,
            body=plain_text or 'Please view this email in an HTML-capable email client.',
            from_email=settings.DEFAULT_FROM_EMAIL,
            to=[recipient],
        )
        msg.attach_alternative(html_content, 'text/html')
        msg.send(fail_silently=False)
        return True
    except Exception as e:
        print(f"Email send error to {recipient}: {e}")
        return False


# ─────────────────────────────────────────
# EMAIL SENDERS
# ─────────────────────────────────────────

def send_verification_email(user) -> bool:
    token            = generate_verification_token(user.pk)
    verification_url = f"{settings.FRONTEND_URL}/verify-email?token={token}"
    expiry           = settings.TOKEN_EXPIRY_HOURS

    html = verification_email_html(user.first_name, verification_url, expiry)
    plain = (
        f"Hi {user.first_name},\n\n"
        f"Please verify your SmartMatch account by visiting:\n{verification_url}\n\n"
        f"This link expires in {expiry} hours."
    )
    return send_html_email(
        subject='Verify Your SmartMatch Account',
        html_content=html,
        recipient=user.email,
        plain_text=plain,
    )


def send_welcome_email(user) -> bool:
    dashboard_url = (
        f"{settings.FRONTEND_URL}/dashboard/employer"
        if user.role == 'employer'
        else f"{settings.FRONTEND_URL}/dashboard/seeker"
    )
    html = welcome_email_html(user.first_name, user.role, dashboard_url)
    plain = f"Hi {user.first_name}, welcome to SmartMatch! Visit {dashboard_url} to get started."
    return send_html_email(
        subject='Welcome to SmartMatch!',
        html_content=html,
        recipient=user.email,
        plain_text=plain,
    )


def send_password_reset_email(user) -> bool:
    token     = generate_password_reset_token(user.pk)
    reset_url = f"{settings.FRONTEND_URL}/reset-password?token={token}"

    html  = password_reset_email_html(user.first_name, reset_url)
    plain = (
        f"Hi {user.first_name},\n\n"
        f"Reset your SmartMatch password at:\n{reset_url}\n\n"
        f"This link expires in 1 hour."
    )
    return send_html_email(
        subject='Reset Your SmartMatch Password',
        html_content=html,
        recipient=user.email,
        plain_text=plain,
    )


def send_application_received_email(employer, applicant_name: str, job_title: str, match_score=None) -> bool:
    dashboard_url = f"{settings.FRONTEND_URL}/dashboard/employer"
    html = application_received_email_html(
        employer.first_name, applicant_name, job_title, match_score, dashboard_url,
    )
    plain = (
        f"Hi {employer.first_name},\n\n"
        f"{applicant_name} applied to your '{job_title}' position."
        + (f" AI Match Score: {round(match_score)}%" if match_score else "")
        + f"\n\nView at: {dashboard_url}"
    )
    return send_html_email(
        subject=f'New Application: {job_title}',
        html_content=html,
        recipient=employer.email,
        plain_text=plain,
    )


def send_status_changed_email(applicant, job_title: str, company: str, new_status: str) -> bool:
    dashboard_url = f"{settings.FRONTEND_URL}/dashboard/seeker/applications"
    html = status_changed_email_html(
        applicant.first_name, job_title, company, new_status, dashboard_url,
    )
    status_labels = {
        'shortlisted':  'You have been shortlisted',
        'interviewing': 'Interview invitation',
        'offered':      'Job offer received',
        'rejected':     'Application not selected',
    }
    label = status_labels.get(new_status, f'Status updated to {new_status}')
    plain = (
        f"Hi {applicant.first_name},\n\n"
        f"{label} for '{job_title}' at {company}.\n\n"
        f"View your applications at: {dashboard_url}"
    )
    return send_html_email(
        subject=f'Application Update: {job_title}',
        html_content=html,
        recipient=applicant.email,
        plain_text=plain,
    )


def send_resume_processed_email(user, skills_count: int) -> bool:
    dashboard_url = f"{settings.FRONTEND_URL}/dashboard/seeker"
    html  = resume_processed_email_html(user.first_name, skills_count, dashboard_url)
    plain = (
        f"Hi {user.first_name},\n\n"
        f"Your resume has been analysed. {skills_count} skills extracted.\n\n"
        f"View your matches at: {dashboard_url}"
    )
    return send_html_email(
        subject='Your Resume Has Been Analysed',
        html_content=html,
        recipient=user.email,
        plain_text=plain,
    )