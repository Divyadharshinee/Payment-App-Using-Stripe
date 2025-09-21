# admin.py (in your payments app)
from django.contrib import admin
from .models import Product, Order, OrderItem

@admin.register(Product)
class ProductAdmin(admin.ModelAdmin):
    list_display = ['name', 'price', 'created_at']
    list_filter = ['created_at']
    search_fields = ['name', 'description']
    list_editable = ['price']

class OrderItemInline(admin.TabularInline):
    model = OrderItem
    extra = 0
    readonly_fields = ['product', 'quantity', 'price']

@admin.register(Order)
class OrderAdmin(admin.ModelAdmin):
    list_display = ['id', 'email', 'first_name', 'last_name', 'total_amount', 'paid', 'created_at']
    list_filter = ['paid', 'created_at']
    search_fields = ['email', 'first_name', 'last_name', 'stripe_payment_intent_id']
    readonly_fields = ['stripe_payment_intent_id', 'created_at']
    inlines = [OrderItemInline]

