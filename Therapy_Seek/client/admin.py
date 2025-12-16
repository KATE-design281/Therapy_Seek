from django.contrib import admin
from .models import ClientProfile, AppointmentRequest
from django.contrib.auth import get_user_model
# Register your models here.
User = get_user_model()

@admin.register(ClientProfile)
class ClientProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'age', 'gender', 'phone', 'created_at')
    search_fields = ('user__username', 'phone', 'gender')
    list_filter = ('gender', 'created_at')

@admin.register(AppointmentRequest)
class AppointmentRequestAdmin(admin.ModelAdmin):
    list_display = ('client', 'therapist', 'requested_date', 'status', 'created_at')
    list_filter = ('status', 'requested_date', 'created_at')
    search_fields = ('client__username', 'therapist__username')
    ordering = ('-requested_date',)



