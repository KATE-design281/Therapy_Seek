from django.urls import path
from . import views

app_name = 'therapist'

urlpatterns = [
    path('dashboard/', views.dashboard_view, name='dashboard'),
    path('clients/', views.clients, name='clients'),
    path('requests/', views.requests, name='requests'),
    path('profile/', views.profile, name='profile'),
    path('requests/accept/<int:request_id>/', views.accept_request, name='accept_request'),
    path('requests/reject/<int:request_id>/', views.reject_request, name='reject_request'),
    path('toggle-sidebar/', views.toggle_sidebar, name='toggle_sidebar'),
]
