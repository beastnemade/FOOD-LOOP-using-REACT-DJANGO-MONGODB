from django.urls import path
from . import views

urlpatterns = [
    # Public listing views
    path('', views.FoodListingListView.as_view(), name='food-listings'),
    path('<int:pk>/', views.FoodListingDetailView.as_view(), name='food-listing-detail'),
    
    # Restaurant specific
    path('my-listings/', views.RestaurantFoodListingView.as_view(), name='my-food-listings'),
    
    # Food requests
    path('requests/', views.FoodRequestListView.as_view(), name='food-requests'),
    path('requests/<int:request_id>/approve/', views.approve_request, name='approve-request'),
    path('requests/<int:request_id>/reject/', views.reject_request, name='reject-request'),
]