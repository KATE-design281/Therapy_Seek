from django.urls import path
from . import views

app_name = 'mediampesa'

urlpatterns = [
    path('', views.index, name='index'),
    path('stk_push/',views.stk_push, name='stk_push'),
    path('waiting/<int:transaction_id>/', views.waiting_page, name='waiting_page'),
    path('callback/', views.callback, name='callback'),
    path('check-status/<int:transaction_id>/',views.check_status, name='check_status'),
    path('payment_success/',views.payment_successful, name='payment_success'),
    path('payment_failed/',views.payment_failed, name='payment_failed'),
    path('payment_cancelled/',views.payment_cancelled, name='payment_cancelled'),
]   
