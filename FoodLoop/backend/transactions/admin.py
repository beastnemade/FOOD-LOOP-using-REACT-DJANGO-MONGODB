from django.contrib import admin
from .models import Transaction, Notification

@admin.register(Transaction)
class TransactionAdmin(admin.ModelAdmin):
    list_display = ('restaurant', 'ngo', 'quantity_transferred', 'status', 'created_at')
    list_filter = ('status', 'created_at')
    search_fields = ('restaurant__business_name', 'ngo__organization_name')

@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display = ('user', 'notification_type', 'title', 'is_read', 'created_at')
    list_filter = ('notification_type', 'is_read', 'created_at')
    search_fields = ('user__email', 'title')