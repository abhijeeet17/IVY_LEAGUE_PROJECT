from django.urls import path
from . import views

app_name = 'incoscore'

urlpatterns = [
    path('leaderboard/', views.leaderboard, name='leaderboard'),
    path('my-score/', views.my_score, name='my_score'),
]
