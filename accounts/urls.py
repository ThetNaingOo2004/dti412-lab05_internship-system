from django.urls import path
from . import views

urlpatterns = [
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('register/', views.register, name='register'),
    path('profile/', views.profile, name='profile'),
    path('profile/update-email/', views.update_email_reauth, name='update_email_reauth'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('lecturer/', views.lecturer_dashboard, name='lecturer_dashboard'),
    path('requests/new/', views.create_request, name='create_request'),
    path('requests/<int:pk>/<str:status>/', views.update_request_status, name='update_request_status'),
]