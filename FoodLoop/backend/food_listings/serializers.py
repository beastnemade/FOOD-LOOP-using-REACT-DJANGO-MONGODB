# food_listings/serializers.py
from rest_framework import serializers
from django.conf import settings
from .models import FoodListing, FoodRequest
from restaurants.serializers import RestaurantListSerializer
from ngos.serializers import NGOListSerializer

class FoodListingSerializer(serializers.ModelSerializer):
    restaurant = RestaurantListSerializer(read_only=True)
    distance = serializers.FloatField(read_only=True)
    is_expired = serializers.ReadOnlyField()
    
    def to_representation(self, instance):
        data = super().to_representation(instance)
        if data.get('image'):
            # Use Django's request object to get the current domain
            request = self.context.get('request')
            if request:
                data['image'] = request.build_absolute_uri(instance.image.url)
            else:
                # Fallback to localhost if no request context
                data['image'] = f"http://localhost:8000{instance.image.url}"
        return data
    
    class Meta:
        model = FoodListing
        fields = '__all__'
        read_only_fields = ('restaurant', 'status', 'created_at', 'updated_at')

class FoodListingCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = FoodListing
        exclude = ('restaurant', 'status')

class FoodRequestSerializer(serializers.ModelSerializer):
    food_listing = FoodListingSerializer(read_only=True)
    ngo = NGOListSerializer(read_only=True)
    
    class Meta:
        model = FoodRequest
        fields = '__all__'
        read_only_fields = ('ngo', 'created_at', 'updated_at')

class FoodRequestCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = FoodRequest
        fields = ('food_listing', 'requested_quantity', 'message', 'pickup_time')