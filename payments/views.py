# views.py
import stripe
import json
from decimal import Decimal
from django.conf import settings
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse, HttpResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from django.contrib import messages
from django.urls import reverse
from .models import Product, Order, OrderItem

stripe.api_key = settings.STRIPE_SECRET_KEY

def product_list(request):
    """Display all products"""
    products = Product.objects.all()
    return render(request, 'product_list.html', {'products': products})

@csrf_exempt
@require_POST
def create_payment_intent(request):
    """Create a Stripe Payment Intent"""
    try:
        data = json.loads(request.body)
        cart = request.session.get('cart', {})
        
        if not cart:
            return JsonResponse({'error': 'Cart is empty'}, status=400)
        
        # Calculate total amount
        total_amount = Decimal('0.00')
        for product_id, quantity in cart.items():
            product = get_object_or_404(Product, id=product_id)
            total_amount += product.price * quantity
        
        # Create Payment Intent
        intent = stripe.PaymentIntent.create(
            amount=int(total_amount * 100),  # Amount in cents
            currency='usd',
            metadata={
                'integration_check': 'accept_a_payment',
                'cart_items': json.dumps(cart)
            }
        )
        
        return JsonResponse({
            'client_secret': intent.client_secret
        })
    
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)

@csrf_exempt
@require_POST
def process_payment(request):
    """Process the payment after successful Stripe confirmation"""
    try:
        data = json.loads(request.body)
        payment_intent_id = data.get('payment_intent_id')
        customer_details = data.get('customer_details', {})
        
        # Verify payment with Stripe
        intent = stripe.PaymentIntent.retrieve(payment_intent_id)
        
        if intent.status == 'succeeded':
            cart = request.session.get('cart', {})
            
            # Create order
            order = Order.objects.create(
                user=request.user if request.user.is_authenticated else None,
                email=customer_details.get('email', ''),
                first_name=customer_details.get('first_name', ''),
                last_name=customer_details.get('last_name', ''),
                address=customer_details.get('address', ''),
                city=customer_details.get('city', ''),
                postal_code=customer_details.get('postal_code', ''),
                total_amount=Decimal(intent.amount / 100),
                stripe_payment_intent_id=payment_intent_id,
                paid=True
            )
            
            # Create order items
            for product_id, quantity in cart.items():
                product = get_object_or_404(Product, id=product_id)
                OrderItem.objects.create(
                    order=order,
                    product=product,
                    quantity=quantity,
                    price=product.price
                )
            
            # Clear cart
            request.session['cart'] = {}
            
            return JsonResponse({
                'success': True,
                'order_id': order.id,
                'redirect_url': reverse('payment_success', kwargs={'order_id': order.id})
            })
        else:
            return JsonResponse({'error': 'Payment not successful'}, status=400)
    
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


def payment_success(request, order_id):
    """Payment success page"""
    order = get_object_or_404(Order, id=order_id)
    return render(request, 'payment_success.html', {'order': order})

def payment_cancelled(request):
    """Payment cancelled page"""
    return render(request, 'payment_cancelled.html')

# views.py - FIXED checkout view
def checkout(request):
    """Checkout page with Stripe Elements"""
    cart = request.session.get('cart', {})
    
    # Debug: Print cart contents
    print(f"Cart contents: {cart}")
    
    if not cart:
        messages.error(request, 'Your cart is empty.')
        return redirect('product_list')
    
    total_amount = Decimal('0.00')
    cart_items = []
    
    for product_id, quantity in cart.items():
        try:
            product = get_object_or_404(Product, id=product_id)
            quantity = int(quantity)  # Ensure quantity is integer
            item_total = product.price * quantity
            total_amount += item_total
            cart_items.append({
                'product': product,
                'quantity': quantity,
                'total': item_total
            })
        except (ValueError, Product.DoesNotExist) as e:
            print(f"Error processing cart item {product_id}: {e}")
            continue
    
    # Ensure we have a valid total
    if total_amount <= 0:
        messages.error(request, 'Invalid cart total. Please try again.')
        return redirect('product_list')
    
    total_cents = int(total_amount * 100)
    
    # Debug: Print calculated values
    print(f"Total amount: {total_amount}")
    print(f"Total cents: {total_cents}")
    
    context = {
        'cart_items': cart_items,
        'total_amount': total_amount,
        'stripe_publishable_key': settings.STRIPE_PUBLISHABLE_KEY,
        'total_cents': total_cents
    }
    
    return render(request, 'checkout.html', context)

# views.py - FIXED add_to_cart view to ensure proper session handling
def add_to_cart(request, product_id):
    """Add product to cart session"""
    try:
        product = get_object_or_404(Product, id=product_id)
        
        # Get or initialize cart
        cart = request.session.get('cart', {})
        
        # Convert product_id to string (session keys are strings)
        product_id_str = str(product_id)
        
        # Add or increment quantity
        if product_id_str in cart:
            cart[product_id_str] = int(cart[product_id_str]) + 1
        else:
            cart[product_id_str] = 1
        
        # Save cart to session
        request.session['cart'] = cart
        request.session.modified = True
        
        messages.success(request, f'{product.name} added to cart!')
        
        # Debug: Print cart after addition
        print(f"Cart after adding {product.name}: {cart}")
        
    except Exception as e:
        print(f"Error adding to cart: {e}")
        messages.error(request, 'Error adding product to cart.')
    
    return redirect('product_list')



# views.py - Add a view to check cart contents (for debugging)
def view_cart(request):
    """View cart contents for debugging"""
    cart = request.session.get('cart', {})
    total_amount = Decimal('0.00')
    cart_items = []
    
    for product_id, quantity in cart.items():
        try:
            product = get_object_or_404(Product, id=product_id)
            quantity = int(quantity)
            item_total = product.price * quantity
            total_amount += item_total
            cart_items.append({
                'product': product,
                'quantity': quantity,
                'total': item_total
            })
        except Exception as e:
            print(f"Error processing cart item: {e}")
    
    return render(request, 'cart.html', {
        'cart_items': cart_items,
        'total_amount': total_amount,
        'cart': cart
    })