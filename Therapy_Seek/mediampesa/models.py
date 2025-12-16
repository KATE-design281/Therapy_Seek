from django.db import models
from django.conf import settings


# Create your models here.
class Transactions(models.Model):
    # transaction id : mpesa's valid transaction id for successfull payments 
    transaction_id = models.CharField(max_length=100, blank=True, null=True)
    phone_number = models.CharField(max_length=15)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    # mpesa receipt number 
    mpesa_receipt_number = models.CharField(max_length=100, blank=True, null=True)
    # pending / complete 
    status = models.CharField(max_length=50, blank=True, null=True)
    description = models.TextField(blank=True, null=True)
    transaction_date = models.DateTimeField(auto_now_add=True) 
    date_created = models.DateTimeField(auto_now_add=True) 
    email = models.EmailField(blank=True,null=True)
    name = models.CharField(max_length=100,blank=True,null=True)
    mpesa_callback_raw = models.JSONField(blank=True,null=True)
    
    def __str__(self):
        print(f"Transaction- {self.mpesa_receipt_number}- {self.status}- {self.date_created}")
        return f"Transaction- {self.mpesa_receipt_number}- {self.status}- {self.date_created}"
def index(request):
    from media_assets.models import MediaAsset
    media = None
    media_id = request.GET.get('media_id')
    if media_id:
        media = MediaAsset.objects.filter(pk=media_id).first()
    return render(request, 'mediampesa/index.html', {'media': media})
