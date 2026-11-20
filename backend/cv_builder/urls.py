from django.urls import path
from . import views

urlpatterns = [
    path('profile/',   views.cv_profile,       name='cv-profile'),
    path('generate/',  views.generate_cv,       name='cv-generate'),
    path('templates/', views.cv_templates,      name='cv-templates'),
    path('history/',   views.my_generated_cvs,  name='cv-history'),
]