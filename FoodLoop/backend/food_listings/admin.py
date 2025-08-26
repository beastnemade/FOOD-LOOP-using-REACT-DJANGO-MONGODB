from django.contrib import admin
from .models import FoodListing, FoodRequest

@admin.register(FoodListing)
class FoodListingAdmin(admin.ModelAdmin):
    list_display = ('title', 'restaurant', 'food_type', 'quantity', 'status', 'created_at')
    list_filter = ('status', 'food_type', 'created_at')
    search_fields = ('title', 'restaurant__business_name')

@admin.register(FoodRequest)
class FoodRequestAdmin(admin.ModelAdmin):
    list_display = ('food_listing', 'ngo', 'requested_quantity', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('food_listing__title', 'ngo__organization_name')