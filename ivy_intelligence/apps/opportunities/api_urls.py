# api_urls.py
from django.urls import path
from .views import api_opportunities_json

urlpatterns = [
    path('', api_opportunities_json, name='api_opportunities'),
]
