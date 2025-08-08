import stripe
from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.conf import settings
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from django.views import View
from django.utils.decorators import method_decorator
import json
from .models import Item, Order

# Set Stripe API key
stripe.api_key = settings.STRIPE_SECRET_KEY


@require_http_methods(["GET"])
def item_detail(request, item_id):
    """Display item details with Stripe checkout button"""
    item = get_object_or_404(Item, id=item_id)
    
    context = {
        'item': item,
        'stripe_publishable_key': settings.STRIPE_PUBLISHABLE_KEY,
    }
    
    return render(request, 'payments/item_detail.html', context)


@csrf_exempt
@require_http_methods(["POST"])
def create_checkout_session(request, item_id):
    """Create Stripe checkout session for item"""
    try:
        item = get_object_or_404(Item, id=item_id)
        
        # Create Stripe checkout session
        checkout_session = stripe.checkout.Session.create(
            payment_method_types=['card'],
            line_items=[{
                'price_data': {
                    'currency': item.currency.lower(),
                    'product_data': {
                        'name': item.name,
                        'description': item.description,
                    },
                    'unit_amount': item.get_stripe_amount(),  # Currency-aware amount
                },
                'quantity': 1,
            }],
            mode='payment',
            success_url=request.build_absolute_uri('/success/'),
            cancel_url=request.build_absolute_uri(f'/item/{item_id}/'),
        )
        
        return JsonResponse({'id': checkout_session.id})
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


@require_http_methods(["GET"])
def success_page(request):
    """Payment success page"""
    return render(request, 'payments/success.html')


@csrf_exempt
@require_http_methods(["POST"])
def create_order_checkout_session(request, order_id):
    """Bonus: Create Stripe checkout session for order with multiple items"""
    try:
        order = get_object_or_404(Order, id=order_id)
        
        # Validate and calculate total (this will check currency consistency)
        try:
            order.calculate_total()
        except ValueError as e:
            return JsonResponse({'error': str(e)}, status=400)
        
        # Build line items from order (all items now guaranteed same currency)
        line_items = []
        for order_item in order.orderitem_set.all():
            line_items.append({
                'price_data': {
                    'currency': order.currency.lower(),  # Use order currency (consistent)
                    'product_data': {
                        'name': order_item.item.name,
                        'description': order_item.item.description,
                    },
                    'unit_amount': order_item.item.get_stripe_amount(),
                },
                'quantity': order_item.quantity,
            })
        
        # Add discounts and taxes
        session_params = {
            'payment_method_types': ['card'],
            'line_items': line_items,
            'mode': 'payment',
            'success_url': request.build_absolute_uri('/success/'),
            'cancel_url': request.build_absolute_uri(f'/order/{order_id}/'),
        }
        
        # Add discounts if any
        discounts = []
        for discount in order.discounts.all():
            coupon_id = create_stripe_coupon(discount, order.currency)
            if coupon_id:
                discounts.append({
                    'coupon': coupon_id
                })
        
        if discounts:
            session_params['discounts'] = discounts
        
        checkout_session = stripe.checkout.Session.create(**session_params)
        
        # Save session ID to order
        order.stripe_session_id = checkout_session.id
        order.save()
        
        return JsonResponse({'id': checkout_session.id})
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


def create_stripe_coupon(discount, currency='usd'):
    """Helper function to create Stripe coupon for discount"""
    try:
        # Create a unique coupon ID to avoid duplicates
        coupon_id = f"discount_{discount.id}_{currency.lower()}"
        
        # Try to retrieve existing coupon first
        try:
            existing_coupon = stripe.Coupon.retrieve(coupon_id)
            return existing_coupon.id
        except stripe.error.InvalidRequestError:
            # Coupon doesn't exist, create new one
            pass
        
        coupon = stripe.Coupon.create(
            id=coupon_id,
            percent_off=int(discount.value) if discount.discount_type == 'percentage' else None,
            amount_off=int(discount.value * 100) if discount.discount_type == 'fixed' else None,
            currency=currency.lower() if discount.discount_type == 'fixed' else None,
            duration='once',
            name=discount.name,
        )
        return coupon.id
    except Exception as e:
        print(f"Error creating coupon: {e}")
        return None


@require_http_methods(["GET"])
def order_detail(request, order_id):
    """Bonus: Display order details with Stripe checkout button"""
    order = get_object_or_404(Order, id=order_id)
    order.calculate_total()  # Recalculate total with discounts and taxes
    
    context = {
        'order': order,
        'stripe_publishable_key': settings.STRIPE_PUBLISHABLE_KEY,
    }
    
    return render(request, 'payments/order_detail.html', context)


# Bonus: PaymentIntent implementation
@csrf_exempt
@require_http_methods(["POST"])
def create_payment_intent(request, item_id):
    """Bonus: Create Stripe PaymentIntent for item"""
    try:
        item = get_object_or_404(Item, id=item_id)
        
        # Create PaymentIntent
        intent = stripe.PaymentIntent.create(
            amount=item.get_stripe_amount(),  # Currency-aware amount
            currency=item.currency.lower(),
            metadata={
                'item_id': item.id,
                'item_name': item.name,
            },
            automatic_payment_methods={
                'enabled': True,
            },
        )
        
        return JsonResponse({
            'client_secret': intent.client_secret,
            'payment_intent_id': intent.id
        })
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


@require_http_methods(["GET"])
def item_payment_intent(request, item_id):
    """Bonus: Display item with PaymentIntent integration"""
    item = get_object_or_404(Item, id=item_id)
    
    context = {
        'item': item,
        'stripe_publishable_key': settings.STRIPE_PUBLISHABLE_KEY,
    }
    
    return render(request, 'payments/item_payment_intent.html', context)


# Webhook handling
@csrf_exempt
@require_http_methods(["POST"])
def stripe_webhook(request):
    """Handle Stripe webhooks for payment confirmations"""
    payload = request.body
    sig_header = request.META.get('HTTP_STRIPE_SIGNATURE')
    endpoint_secret = getattr(settings, 'STRIPE_WEBHOOK_SECRET', None)
    
    if not endpoint_secret:
        return JsonResponse({'error': 'Webhook secret not configured'}, status=400)
    
    try:
        event = stripe.Webhook.construct_event(
            payload, sig_header, endpoint_secret
        )
    except ValueError:
        # Invalid payload
        return JsonResponse({'error': 'Invalid payload'}, status=400)
    except stripe.error.SignatureVerificationError:
        # Invalid signature
        return JsonResponse({'error': 'Invalid signature'}, status=400)
    
    # Handle the event
    if event['type'] == 'payment_intent.succeeded':
        payment_intent = event['data']['object']
        # Handle successful payment
        print(f"PaymentIntent {payment_intent['id']} succeeded!")
        
    elif event['type'] == 'checkout.session.completed':
        session = event['data']['object']
        # Handle successful checkout session
        print(f"Checkout session {session['id']} completed!")
        
        # Update order if it exists
        try:
            order = Order.objects.get(stripe_session_id=session['id'])
            # You could add a status field to track payment completion
            print(f"Order {order.id} payment completed")
        except Order.DoesNotExist:
            pass
            
    else:
        print(f"Unhandled event type: {event['type']}")
    
    return JsonResponse({'status': 'success'})
