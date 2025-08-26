# ngos/urls.py
from django.urls import path
from . import views

urlpatterns = [
    path('profile/', views.NGOProfileView.as_view(), name='ngo-profile'),
    path('dashboard/', views.ngo_dashboard, name='ngo-dashboard'),
    path('list/', views.NGOListView.as_view(), name='ngo-list'),
]