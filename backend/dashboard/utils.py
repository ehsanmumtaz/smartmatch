from .models import Notification


def create_notification(user, notification_type, title, message, action_url=None):
    """
    Helper to create a notification for a user.
    Called from various parts of the app when events happen.

    Usage:
        create_notification(
            user=applicant,
            notification_type='status_changed',
            title='Application Update',
            message='Your application for Python Developer has been shortlisted!',
            action_url='/dashboard/seeker?tab=applied'
        )
    """
    return Notification.objects.create(
        user=user,
        notification_type=notification_type,
        title=title,
        message=message,
        action_url=action_url,
    )


def notify_application_received(employer, applicant, job):
    """Notify employer when someone applies to their job."""
    create_notification(
        user=employer,
        notification_type='application_received',
        title='New Application Received',
        message=(
            f"{applicant.full_name} applied to your "
            f'"{job.title}" position.'
        ),
        action_url='/dashboard/employer/candidates',
    )


def notify_status_changed(applicant, job, new_status):
    """Notify seeker when employer changes their application status."""
    status_messages = {
        'shortlisted':  f'Congratulations! You have been shortlisted for "{job.title}".',
        'interviewing': f'You have been invited for an interview at "{job.company}".',
        'offered':      f'You have received a job offer for "{job.title}" at "{job.company}"!',
        'rejected':     f'Your application for "{job.title}" was not selected this time.',
    }

    message = status_messages.get(
        new_status,
        f'Your application status for "{job.title}" has been updated to {new_status}.'
    )

    create_notification(
        user=applicant,
        notification_type='status_changed',
        title='Application Status Update',
        message=message,
        action_url='/dashboard/seeker/applications',
    )


def notify_resume_processed(user, skills_count):
    """Notify seeker when resume processing completes."""
    create_notification(
        user=user,
        notification_type='resume_processed',
        title='Resume Analyzed Successfully',
        message=(
            f'We extracted {skills_count} skills from your resume. '
            f'Check your match results now!'
        ),
        action_url='/dashboard/seeker',
    )