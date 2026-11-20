from django.urls import path
from . import views

urlpatterns = [
    path('upload/',  views.upload_resume,      name='resume-upload'),
    path('profile/', views.get_resume_profile, name='resume-profile'),
    path('skills/',  views.get_skills,         name='resume-skills'),
    path('status/',  views.resume_status,      name='resume-status'),
    path('delete/',  views.delete_resume,      name='resume-delete'),
]