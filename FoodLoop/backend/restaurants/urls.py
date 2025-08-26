# restaurants/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('profile/', views.RestaurantProfileView.as_view(), name='restaurant-profile'),
    path('dashboard/', views.restaurant_dashboard, name='restaurant-dashboard'),
    path('list/', views.RestaurantListView.as_view(), name='restaurant-list'),
]