# food_listings/views.py
from rest_framework import generics, status, serializers
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.pagination import PageNumberPagination
from django_filters import rest_framework as filters
from django.db.models import Q
from django.utils import timezone
from datetime import datetime, timedelta
import math

from .models import FoodListing, FoodRequest
from .serializers import (
    FoodListingSerializer,
    FoodListingCreateSerializer,
    FoodRequestSerializer,
    FoodRequestCreateSerializer,
)
from restaurants.models import Restaurant
from ngos.models import NGO
from transactions.models import Notification

def calculate_distance(lat1, lon1, lat2, lon2):
    """Calculate distance between two points using Haversine formula"""
    R = 6371  # Earth's radius in kilometers
    
    lat1, lon1, lat2, lon2 = map(math.radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    
    a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
    c = 2 * math.asin(math.sqrt(a))
    
    return R * c

class FoodListingListView(generics.ListAPIView):
    serializer_class = FoodListingSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = PageNumberPagination
    filter_backends = [filters.DjangoFilterBackend]
    filterset_fields = ['food_type', 'status', 'restaurant__business_name']
    
    def get_queryset(self):
        queryset = FoodListing.objects.filter(status='available')
        
        # Filter by location if coordinates provided
        lat = self.request.query_params.get('lat')
        lon = self.request.query_params.get('lon')
        radius = self.request.query_params.get('radius', 10)  # Default 10km radius
        
        if lat and lon:
            try:
                lat, lon = float(lat), float(lon)
                radius = float(radius)
                
                # Get restaurants within radius
                nearby_restaurants = []
                for restaurant in Restaurant.objects.all():
                    if restaurant.latitude and restaurant.longitude:
                        distance = calculate_distance(
                            lat, lon, 
                            restaurant.latitude, restaurant.longitude
                        )
                        if distance <= radius:
                            nearby_restaurants.append(restaurant.id)
                
                queryset = queryset.filter(restaurant__id__in=nearby_restaurants)
            except (ValueError, TypeError):
                pass
        
        # Filter by expiry time (show only non-expired listings)
        queryset = queryset.filter(expiry_time__gt=timezone.now())
        
        return queryset.order_by('expiry_time')
    
    def list(self, request, *args, **kwargs):
        response = super().list(request, *args, **kwargs)
        
        # Add distance information if coordinates provided
        lat = request.query_params.get('lat')
        lon = request.query_params.get('lon')
        
        if lat and lon:
            try:
                lat, lon = float(lat), float(lon)
                for item in response.data['results']:
                    if item['restaurant']['latitude'] and item['restaurant']['longitude']:
                        distance = calculate_distance(
                            lat, lon,
                            item['restaurant']['latitude'],
                            item['restaurant']['longitude']
                        )
                        item['distance'] = round(distance, 1)
            except (ValueError, TypeError):
                pass
        
        return response

class RestaurantFoodListingView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        try:
            restaurant = Restaurant.objects.get(user=self.request.user)
            return FoodListing.objects.filter(restaurant=restaurant)
        except Restaurant.DoesNotExist:
            return FoodListing.objects.none()
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return FoodListingCreateSerializer
        return FoodListingSerializer
    
    def perform_create(self, serializer):
        try:
            restaurant = Restaurant.objects.get(user=self.request.user)
            serializer.save(restaurant=restaurant)
        except Restaurant.DoesNotExist:
            raise serializers.ValidationError({
                "restaurant": "Restaurant profile not found. Please complete your restaurant profile first."
            })

class FoodListingDetailView(generics.RetrieveUpdateDestroyAPIView):
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        if self.request.user.user_type == 'restaurant':
            try:
                restaurant = Restaurant.objects.get(user=self.request.user)
                return FoodListing.objects.filter(restaurant=restaurant)
            except Restaurant.DoesNotExist:
                return FoodListing.objects.none()
        else:
            return FoodListing.objects.all()
    
    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return FoodListingCreateSerializer
        return FoodListingSerializer

class FoodRequestListView(generics.ListCreateAPIView):
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        if self.request.user.user_type == 'ngo':
            try:
                ngo = NGO.objects.get(user=self.request.user)
                return FoodRequest.objects.filter(ngo=ngo)
            except NGO.DoesNotExist:
                return FoodRequest.objects.none()
        elif self.request.user.user_type == 'restaurant':
            try:
                restaurant = Restaurant.objects.get(user=self.request.user)
                return FoodRequest.objects.filter(food_listing__restaurant=restaurant)
            except Restaurant.DoesNotExist:
                return FoodRequest.objects.none()
        return FoodRequest.objects.none()
    
    def get_serializer_class(self):
        if self.request.method == 'POST':
            return FoodRequestCreateSerializer
        return FoodRequestSerializer
    
    def perform_create(self, serializer):
        try:
            ngo = NGO.objects.get(user=self.request.user)
            food_request = serializer.save(ngo=ngo)
            
            # Create notification for restaurant
            Notification.objects.create(
                user=food_request.food_listing.restaurant.user,
                notification_type='new_request',
                title='New Food Request',
                message=f'{ngo.organization_name} has requested "{food_request.food_listing.title}" for {food_request.requested_quantity} servings.',
                related_object_id=food_request.id
            )
        except NGO.DoesNotExist:
            raise serializers.ValidationError("NGO profile not found")

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def approve_request(request, request_id):
    try:
        restaurant = Restaurant.objects.get(user=request.user)
        food_request = FoodRequest.objects.get(
            id=request_id,
            food_listing__restaurant=restaurant,
            status='pending'
        )
        
        food_request.status = 'approved'
        food_request.response_message = request.data.get('message', '')
        food_request.save()
        
        # Update food listing status
        food_request.food_listing.status = 'reserved'
        food_request.food_listing.save()
        
        # Create notification for NGO
        Notification.objects.create(
            user=food_request.ngo.user,
            notification_type='request_approved',
            title='Food Request Approved',
            message=f'Your request for "{food_request.food_listing.title}" has been approved by {restaurant.business_name}.',
            related_object_id=food_request.id
        )
        
        return Response({'message': 'Request approved successfully'})
    except (Restaurant.DoesNotExist, FoodRequest.DoesNotExist):
        return Response({'message': 'Invalid request'}, status=status.HTTP_400_BAD_REQUEST)
    
@api_view(['POST'])
@permission_classes([IsAuthenticated])
def reject_request(request, request_id):
    try:
        restaurant = Restaurant.objects.get(user=request.user)
        food_request = FoodRequest.objects.get(
            id=request_id,
            food_listing__restaurant=restaurant,
            status='pending'
        )

        food_request.status = 'rejected'
        food_request.response_message = request.data.get('message', '')
        food_request.save()

        # Create notification for NGO
        Notification.objects.create(
            user=food_request.ngo.user,
            notification_type='request_rejected',
            title='Food Request Rejected',
            message=f'Your request for "{food_request.food_listing.title}" has been rejected by {restaurant.business_name}.',
            related_object_id=food_request.id
        )

        return Response({'message': 'Request rejected successfully'})
    except (Restaurant.DoesNotExist, FoodRequest.DoesNotExist):
        return Response({'message': 'Invalid request'}, status=status.HTTP_400_BAD_REQUEST)