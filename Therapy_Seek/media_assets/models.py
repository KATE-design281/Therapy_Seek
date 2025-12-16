from django.db import models
from django.conf import settings
import cloudinary
from cloudinary.models import CloudinaryField

# Create your models here.
class MediaAsset(models.Model):
    CATEGORY_CHOICES = [
        ('image', 'Image'),
        ('video', 'Video'),
        ('audio', 'Audio'),
        ('document', 'Document'),
    ]

    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, default='Uploaded and Maintained by TherapySeek')
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='image')
    media_file = CloudinaryField('media', resource_type='auto')
    uploaded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='media_assets')
    uploaded_at = models.DateTimeField(auto_now_add=True)
    created_at = models.DateTimeField(auto_now_add=True)
    is_public = models.BooleanField(default=True)
    views_count = models.IntegerField(default=0)

    class Meta:
        ordering = ['-created_at']
    def can_edit(self, user):
            return user == self.uploaded_by or user.is_superuser

    def can_delete(self,user):
        return user == self.uploaded_by or user.is_superuser

    def __str__(self):
        return self.title

