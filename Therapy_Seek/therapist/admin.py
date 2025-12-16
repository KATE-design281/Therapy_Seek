from django.contrib import admin
from .models import TherapistProfile, Session
from django.contrib.auth import get_user_model
# Register your models here.
User = get_user_model()

@admin.register(TherapistProfile)
class TherapistProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'specialization', 'phone', 'created_at')
    search_fields = ('user__username', 'specialization', 'phone')
    list_filter = ('created_at',)

@admin.register(Session)
class SessionAdmin(admin.ModelAdmin):
    list_display = ('therapist', 'client', 'date', 'completed', 'created_at')
    list_filter = ('completed', 'date', 'created_at')
    search_fields = ('therapist__username', 'client__username')
    ordering = ('-date',)



