from django.urls import path
from . import views

urlpatterns = [
    # Main matching
    path('results/',             views.get_match_results,    name='match-results'),
    path('job/<int:pk>/',        views.get_single_job_match, name='single-job-match'),

    # Admin utilities
    path('compute-embeddings/',  views.compute_all_embeddings, name='compute-embeddings'),
    path('backfill/',            views.backfill_match_scores,  name='backfill-scores'),

    # Demo / debugging
    path('weights-demo/<int:pk>/', views.weights_demo, name='weights-demo'),

    path('cold-start/', views.cold_start_match, name='cold-start-match'),
]