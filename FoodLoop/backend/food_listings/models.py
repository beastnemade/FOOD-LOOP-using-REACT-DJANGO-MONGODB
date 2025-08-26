# food_listings/models.py
from django.db import models
from django.utils import timezone
from restaurants.models import Restaurant
from ngos.models import NGO

class FoodListing(models.Model):
    FOOD_TYPES = [
        ('vegetarian', 'Vegetarian'),
        ('non_vegetarian', 'Non-Vegetarian'),
        ('vegan', 'Vegan'),
        ('mixed', 'Mixed'),
    ]
    
    STATUS_CHOICES = [
        ('available', 'Available'),
        ('reserved', 'Reserved'),
        ('completed', 'Completed'),
        ('expired', 'Expired'),
        ('cancelled', 'Cancelled'),
    ]
    
    restaurant = models.ForeignKey(Restaurant, on_delete=models.CASCADE)
    title = models.CharField(max_length=200)
    description = models.TextField()
    food_type = models.CharField(max_length=20, choices=FOOD_TYPES)
    quantity = models.IntegerField(help_text="Approximate number of servings")
    expiry_time = models.DateTimeField()
    pickup_time_start = models.DateTimeField()
    pickup_time_end = models.DateTimeField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='available')
    image = models.ImageField(upload_to='food_images/', blank=True, null=True)
    special_instructions = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.title} - {self.restaurant.business_name}"
    
    def is_expired(self):
        return timezone.now() > self.expiry_time
    
    def save(self, *args, **kwargs):
        # Auto-expire listings
        if self.is_expired() and self.status == 'available':
            self.status = 'expired'
        super().save(*args, **kwargs)

class FoodRequest(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('completed', 'Completed'),
        ('cancelled', 'Cancelled'),
    ]
    
    food_listing = models.ForeignKey(FoodListing, on_delete=models.CASCADE)
    ngo = models.ForeignKey(NGO, on_delete=models.CASCADE)
    requested_quantity = models.IntegerField()
    message = models.TextField(blank=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    pickup_time = models.DateTimeField()
    response_message = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        unique_together = ['food_listing', 'ngo']  # One request per NGO per listing
    
    def __str__(self):
        return f"{self.ngo.organization_name} - {self.food_listing.title}"