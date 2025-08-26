from django.contrib import admin
from .models import Restaurant

@admin.register(Restaurant)
class RestaurantAdmin(admin.ModelAdmin):
    list_display = ('business_name', 'user', 'city', 'verification_status', 'rating', 'created_at')
    list_filter = ('verification_status', 'city', 'cuisine_types', 'created_at')
    search_fields = ('business_name', 'user__email', 'business_license')
    actions = ['approve_restaurants', 'reject_restaurants']
    
    def approve_restaurants(self, request, queryset):
        queryset.update(verification_status='approved')
    
    def reject_restaurants(self, request, queryset):
        queryset.update(verification_status='rejected')