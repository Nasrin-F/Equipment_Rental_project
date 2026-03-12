from django.contrib import admin
from django.urls import path
from . import views
app_name='myapp'
urlpatterns = [
    path('',views.home,name='home'),
    path('about/',views.about,name='about'),
    path('blog/',views.blog,name='blog'),
    path('contact/',views.contact,name='contact'),
    path('testimonials/',views.testimonials,name='testimonials'),
    path('signup/',views.signup,name='signup'),
    path('login/',views.login_view,name='login'),
    path('logout/',views.logout_view,name='logout'),
    path('verify/',views.verify,name='verify'),
    path('confirm-account/<int:u_id>/',views.confirm_account, name='confirm_account'),
    path('create-account/<int:u_id>/',views.create_account,name='create_account'),
    path('resend/<int:u_id>/',views.resend_otp,name='resend_otp'),
    









]