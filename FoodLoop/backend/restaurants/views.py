# restaurants/views.py
from django.db import transaction
from FoodLoop.backend.ngos.serializers import NGOSerializer
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db.models import Q
from .models import Restaurant
from .serializers import (
    RestaurantSerializer,
    RestaurantCreateSerializer,
    RestaurantListSerializer
)

class RestaurantProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = RestaurantSerializer
    permission_classes = [IsAuthenticated]
    
    def get_object(self):
        restaurant, created = Restaurant.objects.get_or_create(
            user=self.request.user,
            defaults={
                'business_name': 'New Restaurant',
                'business_license': f'TMP_{self.request.user.id}',
                'address': '',
                'city': '',
                'state': '',
                'pincode': '',
                'phone': '',
                'operating_hours_start': '09:00',
                'operating_hours_end': '22:00',
            }
        )
        return restaurant
    
    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return RestaurantCreateSerializer
        return RestaurantSerializer

class RestaurantListView(generics.ListAPIView):
    serializer_class = RestaurantListSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = Restaurant.objects.filter(verification_status='approved')
        search = self.request.query_params.get('search')
        city = self.request.query_params.get('city')
        
        if search:
            queryset = queryset.filter(
                Q(business_name__icontains=search) | 
                Q(cuisine_types__icontains=search)
            )
        
        if city:
            queryset = queryset.filter(city__icontains=city)
            
        return queryset

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def restaurant_dashboard(request):
    try:
        restaurant = Restaurant.objects.get(user=request.user)
        
        # Import here to avoid circular import
        from food_listings.models import FoodListing
        from transactions.models import Transaction
        
        total_listings = FoodListing.objects.filter(restaurant=restaurant).count()
        active_listings = FoodListing.objects.filter(
            restaurant=restaurant, 
            status='available'
        ).count()
        completed_transactions = Transaction.objects.filter(
            restaurant=restaurant,
            status='completed'
        ).count()
        
        total_food_donated = sum([
            t.quantity_transferred for t in Transaction.objects.filter(
                restaurant=restaurant,
                status='completed'
            )
        ])
        
        return Response({
            'restaurant': RestaurantSerializer(restaurant).data,
            'stats': {
                'total_listings': total_listings,
                'active_listings': active_listings,
                'completed_transactions': completed_transactions,
                'total_food_donated': total_food_donated,
            }
        })
    except Restaurant.DoesNotExist:
        return Response({'error': 'Restaurant profile not found'}, 
                       status=status.HTTP_404_NOT_FOUND)
        account
        food listings
        NGOS
        restaurant
        transaction