from django.urls import path
from . import views

app_name = 'client'

urlpatterns = [
    path('', views.dashboard, name='dashboard'),
    path('find-therapist/', views.find_therapist, name='find_therapist'),
    path('my-sessions/', views.my_sessions, name='my_sessions'),
    path('profile/', views.profile, name='profile'),
    path('request-session/<int:therapist_id>/', views.request_session, name='request_session'),
    path('cancel-request/<int:request_id>/', views.cancel_request, name='cancel_request'),
    path('toggle-sidebar/', views.toggle_sidebar, name='toggle_sidebar'),
]



