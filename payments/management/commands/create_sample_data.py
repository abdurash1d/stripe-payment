from django.core.management.base import BaseCommand
from payments.models import Item, Order, OrderItem, Discount, Tax


class Command(BaseCommand):
    help = 'Create sample data for testing the Stripe integration'

    def handle(self, *args, **options):
        # Create sample items
        items_data = [
            {
                'name': 'Premium T-Shirt',
                'description': 'High-quality cotton t-shirt with modern design. Perfect for casual wear.',
                'price': 29.99,
                'currency': 'USD'
            },
            {
                'name': 'Wireless Headphones',
                'description': 'Bluetooth wireless headphones with noise cancellation and 20-hour battery life.',
                'price': 149.99,
                'currency': 'USD'
            },
            {
                'name': 'Coffee Mug',
                'description': 'Ceramic coffee mug with heat-resistant handle. Dishwasher safe.',
                'price': 15.50,
                'currency': 'USD'
            },
            {
                'name': 'Smartphone Case',
                'description': 'Protective case for smartphones with shock absorption and wireless charging support.',
                'price': 24.99,
                'currency': 'USD'
            },
            {
                'name': 'Notebook Set',
                'description': 'Set of 3 premium notebooks with lined pages. Perfect for journaling or note-taking.',
                'price': 18.75,
                'currency': 'USD'
            },
            {
                'name': 'European Chocolate',
                'description': 'Premium Belgian chocolate bar with 70% cocoa content.',
                'price': 12.50,
                'currency': 'EUR'
            }
        ]

        created_items = []
        for item_data in items_data:
            item, created = Item.objects.get_or_create(
                name=item_data['name'],
                defaults=item_data
            )
            if created:
                self.stdout.write(
                    self.style.SUCCESS(f'Created item: {item.name}')
                )
            else:
                self.stdout.write(
                    self.style.WARNING(f'Item already exists: {item.name}')
                )
            created_items.append(item)

        # Create sample discounts
        discounts_data = [
            {
                'name': 'Summer Sale',
                'discount_type': 'percentage',
                'value': 15.00
            },
            {
                'name': 'New Customer Discount',
                'discount_type': 'fixed',
                'value': 5.00
            },
            {
                'name': 'Black Friday',
                'discount_type': 'percentage',
                'value': 25.00
            }
        ]

        created_discounts = []
        for discount_data in discounts_data:
            discount, created = Discount.objects.get_or_create(
                name=discount_data['name'],
                defaults=discount_data
            )
            if created:
                self.stdout.write(
                    self.style.SUCCESS(f'Created discount: {discount.name}')
                )
            created_discounts.append(discount)

        # Create sample taxes
        taxes_data = [
            {
                'name': 'Sales Tax',
                'tax_type': 'percentage',
                'rate': 8.25
            },
            {
                'name': 'Processing Fee',
                'tax_type': 'fixed',
                'amount': 2.50
            }
        ]

        created_taxes = []
        for tax_data in taxes_data:
            tax, created = Tax.objects.get_or_create(
                name=tax_data['name'],
                defaults=tax_data
            )
            if created:
                self.stdout.write(
                    self.style.SUCCESS(f'Created tax: {tax.name}')
                )
            created_taxes.append(tax)

        # Create a sample order
        if created_items and len(created_items) >= 3:
            order, created = Order.objects.get_or_create(
                id=1,
                defaults={'currency': 'USD'}
            )
            
            if created:
                # Add items to order
                OrderItem.objects.create(order=order, item=created_items[0], quantity=2)
                OrderItem.objects.create(order=order, item=created_items[1], quantity=1)
                OrderItem.objects.create(order=order, item=created_items[2], quantity=3)
                
                # Add discount and tax
                if created_discounts:
                    order.discounts.add(created_discounts[0])
                if created_taxes:
                    order.taxes.add(created_taxes[0])
                
                order.calculate_total()
                
                self.stdout.write(
                    self.style.SUCCESS(f'Created sample order: Order #{order.id}')
                )

        self.stdout.write(
            self.style.SUCCESS('Sample data creation completed!')
        )
        self.stdout.write(
            self.style.SUCCESS('You can now test the application at:')
        )
        self.stdout.write('- Item 1: http://localhost:8000/item/1/')
        self.stdout.write('- Item 2: http://localhost:8000/item/2/')
        self.stdout.write('- Order 1: http://localhost:8000/order/1/')
        self.stdout.write('- Admin: http://localhost:8000/admin/')
