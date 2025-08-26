# restaurants/serializers.py
from rest_framework import serializers
from .models import Restaurant
from accounts.serializers import UserProfileSerializer

class RestaurantSerializer(serializers.ModelSerializer):
    user = UserProfileSerializer(read_only=True)
    
    class Meta:
        model = Restaurant
        fields = '__all__'
        read_only_fields = ('user', 'verification_status', 'rating', 'total_ratings', 'created_at', 'updated_at')

class RestaurantCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Restaurant
        exclude = ('user', 'verification_status', 'rating', 'total_ratings')

class RestaurantListSerializer(serializers.ModelSerializer):
    distance = serializers.FloatField(read_only=True)
    
    class Meta:
        model = Restaurant
        fields = ('id', 'business_name', 'cuisine_types', 'city', 'rating', 'distance')