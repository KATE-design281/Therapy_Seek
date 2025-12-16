from django.db import models
from django.contrib.auth import get_user_model
from django.conf import settings

# Create your models here.
User = get_user_model()

class ClientProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='client_profile')
    age = models.PositiveIntegerField(null=True, blank=True)
    gender = models.CharField(max_length=20, blank=True)
    phone = models.CharField(max_length=20, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.user.username

class AppointmentRequest(models.Model):
    client = models.ForeignKey(User, on_delete=models.CASCADE, related_name='appointments')
    therapist = models.ForeignKey(User, on_delete=models.CASCADE, related_name='appointments_requests')
    requested_date = models.DateTimeField()
    status_choices = [
        ('pending', 'Pending'),
        ('accepted', 'Accepted'),
        ('declined', 'Declined'),
    ]
    status = models.CharField(max_length=10, choices=status_choices, default='pending')
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.client.username} -> {self.therapist.username} ({self.status})"

class SessionRequest(models.Model):
    client = models.ForeignKey(settings.AUTH_USER_MODEL, related_name='client_requests', on_delete=models.CASCADE)
    therapist = models.ForeignKey(settings.AUTH_USER_MODEL, related_name='therapist_requests', on_delete=models.CASCADE)
    status = models.CharField(max_length=20, default="Pending")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.client.username} -> {self.therapist.username} ({self.status})"
