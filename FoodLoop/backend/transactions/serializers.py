# transactions/serializers.py
from rest_framework import serializers
from .models import Transaction, Notification
from food_listings.serializers import FoodListingSerializer, FoodRequestSerializer
from restaurants.serializers import RestaurantListSerializer
from ngos.serializers import NGOListSerializer

class TransactionSerializer(serializers.ModelSerializer):
    food_listing = FoodListingSerializer(read_only=True)
    food_request = FoodRequestSerializer(read_only=True)
    restaurant = RestaurantListSerializer(read_only=True)
    ngo = NGOListSerializer(read_only=True)
    
    class Meta:
        model = Transaction
        fields = '__all__'

class TransactionCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Transaction
        fields = ('food_request', 'quantity_transferred', 'pickup_time', 'notes')

class RatingSerializer(serializers.Serializer):
    rating = serializers.IntegerField(min_value=1, max_value=5)
    feedback = serializers.CharField(max_length=500, required=False, allow_blank=True)

class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Notification
        fields = '__all__'
        read_only_fields = ('user', 'created_at')