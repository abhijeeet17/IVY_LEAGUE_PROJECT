# opportunities/urls.py
from django.urls import path
from . import views

app_name = 'opportunities'

urlpatterns = [
    path('', views.opportunity_list, name='list'),
    path('<int:pk>/', views.opportunity_detail, name='detail'),
    path('<int:pk>/apply/', views.apply_to_opportunity, name='apply'),
    path('my-applications/', views.my_applications, name='my_applications'),
    path('scraper/status/', views.scraper_status, name='scraper_status'),
    path('scraper/trigger/', views.trigger_scrape, name='trigger_scrape'),
]
