from django.db import models
from django.contrib.auth.models import AbstractUser


# Create your models here.

class User(AbstractUser):
    mobilenum=models.CharField(max_length=10, blank=True,null=True)
    address=models.TextField(max_length=50, blank=True,null=True)
    nationality=models.TextField(max_length=10, blank=True,null=True)
    otp=models.TextField(max_length=6,blank=True,null=True)
    expiry_time=models.DateTimeField(blank=True,null=True)
    

    active=models.BooleanField(default=False)
    