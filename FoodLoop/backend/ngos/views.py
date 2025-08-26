# ngos/views.py
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.db.models import Q
from .models import NGO
from .serializers import (
    NGOSerializer,
    NGOCreateSerializer,
    NGOListSerializer
)

class NGOProfileView(generics.RetrieveUpdateAPIView):
    serializer_class = NGOSerializer
    permission_classes = [IsAuthenticated]
    
    def get_object(self):
        ngo, created = NGO.objects.get_or_create(
            user=self.request.user,
            defaults={
                'organization_name': 'New NGO',
                'registration_number': f'TMP_{self.request.user.id}',
                'address': '',
                'city': '',
                'state': '',
                'pincode': '',
                'phone': '',
                'beneficiary_count': 0,
                'description': '',
            }
        )
        return ngo
    
    def get_serializer_class(self):
        if self.request.method in ['PUT', 'PATCH']:
            return NGOCreateSerializer
        return NGOSerializer

class NGOListView(generics.ListAPIView):
    serializer_class = NGOListSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = NGO.objects.filter(verification_status='approved')
        search = self.request.query_params.get('search')
        city = self.request.query_params.get('city')
        
        if search:
            queryset = queryset.filter(
                Q(organization_name__icontains=search) | 
                Q(service_areas__icontains=search)
            )
        
        if city:
            queryset = queryset.filter(
                Q(city__icontains=city) |
                Q(service_areas__icontains=city)
            )
            
        return queryset

@api_view(['GET'])
@permission_classes([IsAuthenticated])
def ngo_dashboard(request):
    try:
        ngo = NGO.objects.get(user=request.user)
        
        # Import here to avoid circular import
        from food_listings.models import FoodRequest
        from transactions.models import Transaction
        
        total_requests = FoodRequest.objects.filter(ngo=ngo).count()
        pending_requests = FoodRequest.objects.filter(
            ngo=ngo, 
            status='pending'
        ).count()
        completed_transactions = Transaction.objects.filter(
            ngo=ngo,
            status='completed'
        ).count()
        
        total_food_received = sum([
            t.quantity_transferred for t in Transaction.objects.filter(
                ngo=ngo,
                status='completed'
            )
        ])
        
        return Response({
            'ngo': NGOSerializer(ngo).data,
            'stats': {
                'total_requests': total_requests,
                'pending_requests': pending_requests,
                'completed_transactions': completed_transactions,
                'total_food_received': total_food_received,
            }
        })
    except NGO.DoesNotExist:
        return Response({'error': 'NGO profile not found'}, 
                       status=status.HTTP_404_NOT_FOUND)