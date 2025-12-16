from django.contrib.auth.models import AbstractUser
from django.db import models

# Create your models here.
class User(AbstractUser):
    USER_TYPE_CHOICES = (
        ('client', 'Client'),
        ('therapist', 'Therapist'),
    )

    # table columns
    user_type = models.CharField(max_length=10, choices=USER_TYPE_CHOICES)
    bio = models.TextField(blank=True, null=True)
    profile_picture = models.ImageField(upload_to='profile_pictures/', blank=True, null=True)
    license_number = models.CharField(max_length=50, blank=True, null=True)
    specialties = models.TextField(blank=True, null=True)
    availability = models.TextField(blank=True, null=True)
    contact_info = models.TextField(blank=True, null=True)
    insurance_accepted = models.TextField(blank=True, null=True)
    session_types = models.TextField(blank=True, null=True)
    fees = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    location = models.CharField(max_length=255, blank=True, null=True)
    languages_spoken = models.TextField(blank=True, null=True)

    # methods they can access
    def __str__(self):
        return f"{self.username} - {self.email}"

    def is_therapist(self):
        return self.user_type == 'therapist'

    def is_client(self):
        return self.user_type == 'client'
