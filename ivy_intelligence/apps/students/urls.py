from django.urls import path
from . import views

app_name = 'students'

urlpatterns = [
    path('register/', views.student_register, name='register'),
    path('login/', views.student_login, name='login'),
    path('logout/', views.student_logout, name='logout'),
    path('profile/', views.profile_view, name='profile'),
    path('profile/edit/', views.profile_edit, name='profile_edit'),
    path('profile/<str:username>/', views.profile_view, name='public_profile'),
    path('achievements/add/', views.add_achievement, name='add_achievement'),
]
