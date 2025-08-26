# transactions/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('', views.TransactionListView.as_view(), name='transactions'),
    path('create/', views.create_transaction, name='create-transaction'),
    path('<int:transaction_id>/complete/', views.complete_transaction, name='complete-transaction'),
    path('<int:transaction_id>/rate/', views.rate_transaction, name='rate-transaction'),
    
    # Notifications
    path('notifications/', views.NotificationListView.as_view(), name='notifications'),
    path('notifications/mark-read/', views.mark_notifications_read, name='mark-notifications-read'),
]