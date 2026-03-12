from django.contrib import admin
from django.urls import path
from django.conf import settings 
from django.conf.urls.static import static 
from . import views

app_name = 'mynewapp'

urlpatterns = [
    path('profile/', views.profile, name='myprofile'),
    path('onrent/', views.on_rent, name='onrent'),
    path('rented/', views.rented_tools, name='rented'),
    path('toolsonrent/', views.addtoolsonrent, name='tooldetails'),
    path('delete/<int:tool_id>/', views.deletetool, name='deletepage'),
    path('editproduct/<int:tool_id>/', views.edittool, name='edit'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('listing/', views.listing, name='listing'),
    path('tool_view/<int:tool_id>/', views.tool_view, name='toolview'),
    path('booktool/<int:tool_id>/', views.booktool, name='booktool'),
    path('mybookings/', views.mybookings, name='mybookings'),
    path('owner_request/', views.owner_request, name='owner_request'),
    path('booking/<int:booking_id>/<str:action>/', views.update_booking, name='update_booking'),
    path('receipt/<int:booking_id>/', views.view_receipt, name='view_receipt'),
    path('tools/<int:tool_id>/check_availability/', views.check_availability, name='check_availability'),
    path('add-to-cart/<int:tool_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/', views.cart_view, name='cart'),
    path('remove-from-cart/<int:tool_id>/', views.remove_from_cart, name='remove_from_cart'),
    path('checkout/', views.checkout, name='checkout'),
    path('update-cart/<int:tool_id>/<str:action>/', views.update_cart, name='update_cart'),
    path('ai-negotiation/', views.ai_negotiation, name='ai_negotiation'),
]

# 👇 IMPORTANT: Put this on a new line
urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)