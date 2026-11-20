from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/auth/', include('users.urls')),      # ← must be here
    path('api/jobs/', include('jobs.urls')),
    path('api/resume/', include('resume_parser.urls')),
    path('api/matching/', include('matching.urls')),
    path('api/roadmap/', include('career_roadmap.urls')),
    path('api/dashboard/', include('dashboard.urls')),
    path('api/cv/', include('cv_builder.urls')),
    path('api/messaging/', include('messaging.urls')),
]

if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
    urlpatterns += static(settings.STATIC_URL, document_root=settings.STATIC_ROOT)