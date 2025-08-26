# transactions/views.py
from rest_framework import generics, status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.utils import timezone
from .models import Transaction, Notification
from restaurants.models import Restaurant
from ngos.models import NGO
from food_listings.models import FoodRequest
from .serializers import (
    TransactionSerializer,
    TransactionCreateSerializer,
    RatingSerializer,
    NotificationSerializer,
)

class TransactionListView(generics.ListAPIView):
    serializer_class = TransactionSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        user = self.request.user
        if user.user_type == 'restaurant':
            try:
                restaurant = Restaurant.objects.get(user=user)
                return Transaction.objects.filter(restaurant=restaurant)
            except Restaurant.DoesNotExist:
                return Transaction.objects.none()
        elif user.user_type == 'ngo':
            try:
                ngo = NGO.objects.get(user=user)
                return Transaction.objects.filter(ngo=ngo)
            except NGO.DoesNotExist:
                return Transaction.objects.none()
        return Transaction.objects.none()

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def create_transaction(request):
    """Create transaction from approved food request"""
    try:
        if request.user.user_type != 'restaurant':
            return Response({'error': 'Only restaurants can create transactions'}, 
                           status=status.HTTP_403_FORBIDDEN)
        
        restaurant = Restaurant.objects.get(user=request.user)
        food_request = FoodRequest.objects.get(
            id=request.data.get('food_request_id'),
            food_listing__restaurant=restaurant,
            status='approved'
        )
        
        # Create transaction
        transaction = Transaction.objects.create(
            food_listing=food_request.food_listing,
            food_request=food_request,
            restaurant=restaurant,
            ngo=food_request.ngo,
            quantity_transferred=request.data.get('quantity_transferred', food_request.requested_quantity),
            pickup_time=food_request.pickup_time,
            notes=request.data.get('notes', ''),
            status='in_progress'
        )
        
        # Update request status
        food_request.status = 'completed'
        food_request.save()
        
        # Create notification for NGO
        Notification.objects.create(
            user=food_request.ngo.user,
            notification_type='transaction_completed',
            title='Food Ready for Pickup',
            message=f'Your food request for "{food_request.food_listing.title}" has been confirmed. Please pickup at the scheduled time.',
            related_object_id=transaction.id
        )
        
        return Response(TransactionSerializer(transaction, context={'request': request}).data, status=status.HTTP_201_CREATED)
    
    except (Restaurant.DoesNotExist, FoodRequest.DoesNotExist) as e:
        return Response({'error': str(e)}, status=status.HTTP_404_NOT_FOUND)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def complete_transaction(request, transaction_id):
    """Mark transaction as completed"""
    try:
        user = request.user
        transaction = Transaction.objects.get(id=transaction_id)
        
        # Check if user is authorized
        if user.user_type == 'restaurant' and transaction.restaurant.user != user:
            return Response({'error': 'Not authorized'}, status=status.HTTP_403_FORBIDDEN)
        elif user.user_type == 'ngo' and transaction.ngo.user != user:
            return Response({'error': 'Not authorized'}, status=status.HTTP_403_FORBIDDEN)
        
        transaction.status = 'completed'
        transaction.completion_time = timezone.now()
        transaction.save()
        
        # Update food listing status
        transaction.food_listing.status = 'completed'
        transaction.food_listing.save()
        
        return Response({'message': 'Transaction completed successfully'})
    
    except Transaction.DoesNotExist:
        return Response({'error': 'Transaction not found'}, status=status.HTTP_404_NOT_FOUND)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def rate_transaction(request, transaction_id):
    """Rate a completed transaction"""
    try:
        user = request.user
        transaction = Transaction.objects.get(id=transaction_id, status='completed')
        
        serializer = RatingSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        rating = serializer.validated_data['rating']
        feedback = serializer.validated_data.get('feedback', '')
        
        if user.user_type == 'restaurant' and transaction.restaurant.user == user:
            # Restaurant rating NGO
            transaction.restaurant_rating = rating
            transaction.restaurant_feedback = feedback
            transaction.save()
            
            # Update NGO rating
            transaction.ngo.update_rating(rating)
            
            # Create notification for NGO
            Notification.objects.create(
                user=transaction.ngo.user,
                notification_type='new_rating',
                title='New Rating Received',
                message=f'{transaction.restaurant.business_name} rated your service {rating}/5',
                related_object_id=transaction.id
            )
            
        elif user.user_type == 'ngo' and transaction.ngo.user == user:
            # NGO rating Restaurant
            transaction.ngo_rating = rating
            transaction.ngo_feedback = feedback
            transaction.save()
            
            # Update Restaurant rating
            transaction.restaurant.update_rating(rating)
            
            # Create notification for Restaurant
            Notification.objects.create(
                user=transaction.restaurant.user,
                notification_type='new_rating',
                title='New Rating Received',
                message=f'{transaction.ngo.organization_name} rated your service {rating}/5',
                related_object_id=transaction.id
            )
        else:
            return Response({'error': 'Not authorized to rate this transaction'}, 
                           status=status.HTTP_403_FORBIDDEN)
        
        return Response({'message': 'Rating submitted successfully'})
    
    except Transaction.DoesNotExist:
        return Response({'error': 'Transaction not found'}, status=status.HTTP_404_NOT_FOUND)

class NotificationListView(generics.ListAPIView):
    serializer_class = NotificationSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        return Notification.objects.filter(user=self.request.user)

@api_view(['POST'])
@permission_classes([IsAuthenticated])
def mark_notifications_read(request):
    """Mark notifications as read"""
    notification_ids = request.data.get('notification_ids', [])
    if notification_ids:
        Notification.objects.filter(
            user=request.user,
            id__in=notification_ids
        ).update(is_read=True)
    else:
        # Mark all as read
        Notification.objects.filter(user=request.user).update(is_read=True)
    
    return Response({'message': 'Notifications marked as read'})