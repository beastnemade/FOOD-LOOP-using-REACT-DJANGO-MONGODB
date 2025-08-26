# ngos/serializers.py
from rest_framework import serializers
from .models import NGO
from accounts.serializers import UserProfileSerializer

class NGOSerializer(serializers.ModelSerializer):
    user = UserProfileSerializer(read_only=True)
    
    class Meta:
        model = NGO
        fields = '__all__'
        read_only_fields = ('user', 'verification_status', 'rating', 'total_ratings', 'created_at', 'updated_at')

class NGOCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model = NGO
        exclude = ('user', 'verification_status', 'rating', 'total_ratings')

class NGOListSerializer(serializers.ModelSerializer):
    distance = serializers.FloatField(read_only=True)
    
    class Meta:
        model = NGO
        fields = ('id', 'organization_name', 'service_areas', 'city', 'beneficiary_count', 'rating', 'distance')