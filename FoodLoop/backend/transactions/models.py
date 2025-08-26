# transactions/models.py
from django.db import models
from restaurants.models import Restaurant
from ngos.models import NGO
from food_listings.models import FoodListing, FoodRequest

class Transaction(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('in_progress', 'In Progress'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    food_listing = models.ForeignKey(FoodListing, on_delete=models.CASCADE)
    food_request = models.ForeignKey(FoodRequest, on_delete=models.CASCADE)
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE)
    ngo = models.ForeignKey(NGO, on_delete=models.CASCADE)
    
    quantity_transferred = models.IntegerField()
    pickup_time = models.DateTimeField()
    completion_time = models.DateTimeField(null=True, blank=True)
    
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    
    # Ratings
    restaurant_rating = models.IntegerField(null=True, blank=True, help_text="Rating by restaurant (1-5)")
    ngo_rating = models.IntegerField(null=True, blank=True, help_text="Rating by NGO (1-5)")
    
    # Feedback
    restaurant_feedback = models.TextField(blank=True)
    ngo_feedback = models.TextField(blank=True)
    
    notes = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"Transaction: {self.restaurant.business_name} -> {self.ngo.organization_name}"

class Notification(models.Model):
    NOTIFICATION_TYPES = [
        ('new_request', 'New Food Request'),
        ('request_approved', 'Request Approved'),
        ('request_rejected', 'Request Rejected'),
        ('pickup_reminder', 'Pickup Reminder'),
        ('transaction_completed', 'Transaction Completed'),
        ('new_rating', 'New Rating'),
    ]
    
    user = models.ForeignKey('accounts.User', on_delete=models.CASCADE)
    notification_type = models.CharField(max_length=30, choices=NOTIFICATION_TYPES)
    title = models.CharField(max_length=200)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    related_object_id = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.user.email} - {self.title}"