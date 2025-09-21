# management/commands/create_sample_products.py
# Create this directory structure: payments/management/commands/
from django.core.management.base import BaseCommand
from payments.models import Product

class Command(BaseCommand):
    help = 'Create sample products for testing'

    def handle(self, *args, **options):
        products = [
            {
                'name': 'Wireless Headphones',
                'description': 'High-quality wireless headphones with noise cancellation.',
                'price': 199.99
            },
            {
                'name': 'Smartphone Case',
                'description': 'Protective case for your smartphone with premium materials.',
                'price': 29.99
            },
            {
                'name': 'Laptop Stand',
                'description': 'Ergonomic laptop stand for better posture and productivity.',
                'price': 79.99
            },
            {
                'name': 'Coffee Mug',
                'description': 'Premium ceramic coffee mug with heat retention technology.',
                'price': 19.99
            },
            {
                'name': 'Bluetooth Speaker',
                'description': 'Portable Bluetooth speaker with exceptional sound quality.',
                'price': 89.99
            }
        ]

        for product_data in products:
            product, created = Product.objects.get_or_create(
                name=product_data['name'],
                defaults=product_data
            )
            if created:
                self.stdout.write(
                    self.style.SUCCESS(f'Successfully created product: {product.name}')
                )
            else:
                self.stdout.write(
                    self.style.WARNING(f'Product already exists: {product.name}')
                )

