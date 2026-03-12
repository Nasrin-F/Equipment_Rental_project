from django.contrib import admin
from django.urls import path
from django.conf import settings 
from  django.conf.urls.static import static 
from . import views
app_name='dashboard'

urlpatterns = [
    path('dashboard/',views.mydashboard,name='mydashboard'),
    path('login/',views.stafflogin,name='stafflogin'),
    path('users/', views.view_users, name='view_users'),
    path('users/delete/<int:user_id>/', views.delete_user, name='delete_user'),
    path('bookings/', views.view_bookings, name='view_bookings'),
    path('revenue/', views.revenue_report, name='revenue_report'),
    path('bookings/delete/<int:booking_id>/', views.delete_booking, name='delete_booking'),
    path('tools/', views.view_tools, name='view_tools'),             
    path('tools/delete/<int:tool_id>/', views.delete_tool, name='delete_tool'), 
 

]