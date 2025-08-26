# restaurants/models.py
from django.db import models
from accounts.models import User

class Restaurant(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    business_name = models.CharField(max_length=200)
    business_license = models.CharField(max_length=100, unique=True)
    cuisine_types = models.JSONField(default=list)  # Store as list of strings
    address = models.TextField()
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    pincode = models.CharField(max_length=10)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    phone = models.CharField(max_length=15)
    operating_hours_start = models.TimeField()
    operating_hours_end = models.TimeField()
    description = models.TextField(blank=True)
    verification_status = models.CharField(
        max_length=20,
        choices=[
            ('pending', 'Pending'),
            ('approved', 'Approved'),
            ('rejected', 'Rejected')
        ],
        default='pending'
    )
    rating = models.FloatField(default=0.0)
    total_ratings = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    def __str__(self):
        return self.business_name

    def update_rating(self, new_rating):
        total_sum = (self.rating * self.total_ratings) + new_rating
        self.total_ratings += 1
        self.rating = total_sum / self.total_ratings
        self.save()