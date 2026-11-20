from django.urls import path
from . import views

urlpatterns = [

    # ── Job Listings (public + employer) ──────────────────────
    path('', views.jobs_list_create, name='jobs-list-create'),
    path('my-jobs/', views.my_jobs, name='my-jobs'),
    path('stats/', views.employer_stats, name='employer-stats'),

    # ── Admin: scraped job approval ───────────────────────────
    path('pending/', views.pending_jobs, name='pending-jobs'),

    # ── Applications (seeker) ─────────────────────────────────
    path('applications/my/', views.my_applications, name='my-applications'),
    path(
        'applications/<int:pk>/withdraw/',
        views.withdraw_application,
        name='withdraw-application',
    ),
    path(
        'applications/<int:pk>/status/',
        views.update_application_status,
        name='update-application-status',
    ),

    # ── Job detail + CRUD (must come AFTER named paths) ───────
    path('<int:pk>/', views.job_detail, name='job-detail'),
    path('<int:pk>/toggle-status/', views.toggle_job_status, name='toggle-job-status'),
    path('<int:pk>/approve/', views.approve_job, name='approve-job'),
    path('<int:pk>/reject/', views.reject_job, name='reject-job'),

    # ── Applications per job ───────────────────────────────────
    path('<int:pk>/apply/', views.apply_to_job, name='apply-to-job'),
    path('<int:pk>/save/', views.save_job, name='save-job'),
    path('<int:pk>/candidates/', views.job_candidates, name='job-candidates'),

    # Add these to the existing urlpatterns list
    path('admin/stats/',              views.admin_stats,                   name='admin-stats'),
    path('admin/bulk-approve/',       views.bulk_approve_jobs,             name='bulk-approve'),
    path('admin/bulk-reject/',        views.bulk_reject_jobs,              name='bulk-reject'),
    path('admin/compute-embeddings/', views.compute_pending_embeddings_view, name='admin-compute-embeddings'),
    
    path('applications/<int:application_id>/resume/', views.download_applicant_resume, name='download-resume'),
]