# urls.py (in your payments app)
from django.urls import path
from . import views

urlpatterns = [
    path('', views.product_list, name='product_list'),
    path('checkout/', views.checkout, name='checkout'),
    path('add-to-cart/<int:product_id>/', views.add_to_cart, name='add_to_cart'),

    
    path('create-payment-intent/', views.create_payment_intent, name='create_payment_intent'),
    path('process-payment/', views.process_payment, name='process_payment'),
    path('payment-success/<int:order_id>/', views.payment_success, name='payment_success'),
    path('payment-cancelled/', views.payment_cancelled, name='payment_cancelled'),
]
