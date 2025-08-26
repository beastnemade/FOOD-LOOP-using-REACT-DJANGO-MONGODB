from django.contrib import admin
from .models import NGO

@admin.register(NGO)
class NGOAdmin(admin.ModelAdmin):
    list_display = ('organization_name', 'user', 'city', 'verification_status', 'beneficiary_count', 'created_at')
    list_filter = ('verification_status', 'city', 'created_at')
    search_fields = ('organization_name', 'user__email', 'registration_number')
    actions = ['approve_ngos', 'reject_ngos']
    
    def approve_ngos(self, request, queryset):
        queryset.update(verification_status='approved')
    
    def reject_ngos(self, request, queryset):
        queryset.update(verification_status='rejected')