# ngos/models.py
from django.db import models
from accounts.models import User

class NGO(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    organization_name = models.CharField(max_length=200)
    registration_number = models.CharField(max_length=100, unique=True)
    service_areas = models.JSONField(default=list)  # List of cities/areas served
    address = models.TextField()
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    pincode = models.CharField(max_length=10)
    latitude = models.FloatField(null=True, blank=True)
    longitude = models.FloatField(null=True, blank=True)
    phone = models.CharField(max_length=15)
    beneficiary_count = models.IntegerField(help_text="Number of people served regularly")
    description = models.TextField()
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
        return self.organization_name

    def update_rating(self, new_rating):
        total_sum = (self.rating * self.total_ratings) + new_rating
        self.total_ratings += 1
        self.rating = total_sum / self.total_ratings
        self.save()