from django.db import models
from django.contrib.auth import get_user_model
# Create your models here.

User = get_user_model()

class TherapistProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='therapist_profile')
    specialization = models.CharField(max_length=255, blank=True)
    bio = models.TextField(blank=True)
    phone = models.CharField(max_length=20, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user.username

class Session(models.Model):
    therapist = models.ForeignKey(User, on_delete=models.CASCADE, related_name='therapist_sessions')
    client = models.ForeignKey(User, on_delete=models.CASCADE, related_name='client_sessions')
    date = models.DateTimeField()
    notes = models.TextField(blank=True)
    completed = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Session: {self.therapist.username} with {self.client.username} on {self.date.strftime('%Y-%m-%d %H:%M')}"



