from django.urls import path
from . import views

app_name = 'payments'

urlpatterns = [
    path('item/<int:item_id>/', views.item_detail, name='item_detail'),
    path('buy/<int:item_id>/', views.create_checkout_session, name='create_checkout_session'),
    path('success/', views.success_page, name='success'),
    # Bonus: Order endpoints
    path('order/<int:order_id>/', views.order_detail, name='order_detail'),
    path('buy-order/<int:order_id>/', views.create_order_checkout_session, name='create_order_checkout_session'),
    # Bonus: PaymentIntent endpoints
    path('item-intent/<int:item_id>/', views.item_payment_intent, name='item_payment_intent'),
    path('create-payment-intent/<int:item_id>/', views.create_payment_intent, name='create_payment_intent'),
    # Webhook endpoint
    path('stripe-webhook/', views.stripe_webhook, name='stripe_webhook'),
]
