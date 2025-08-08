from django.db import models
from django.core.validators import MinValueValidator
from django.core.exceptions import ValidationError
from decimal import Decimal


class Item(models.Model):
    # Currencies with no decimal places (amounts in smallest unit)
    ZERO_DECIMAL_CURRENCIES = ['JPY', 'KRW', 'VND', 'CLP', 'ISK', 'UGX']
    
    name = models.CharField(max_length=200)
    description = models.TextField()
    price = models.DecimalField(
        max_digits=10, 
        decimal_places=2,
        validators=[MinValueValidator(0.01)]
    )
    currency = models.CharField(max_length=3, default='USD')  # Bonus feature
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def clean(self):
        """Validate price based on currency decimal requirements"""
        super().clean()
        if self.currency in self.ZERO_DECIMAL_CURRENCIES:
            # For zero-decimal currencies, price should be whole numbers
            if self.price != self.price.quantize(Decimal('1')):
                raise ValidationError({
                    'price': f'Currency {self.currency} does not support decimal places. Use whole numbers only.'
                })
        else:
            # For other currencies, ensure minimum amount
            if self.price < Decimal('0.01'):
                raise ValidationError({
                    'price': f'Minimum amount for {self.currency} is 0.01'
                })
    
    def get_stripe_amount(self):
        """Get amount in Stripe's smallest currency unit (cents for most currencies)"""
        if self.currency in self.ZERO_DECIMAL_CURRENCIES:
            return int(self.price)  # Already in smallest unit
        else:
            return int(self.price * 100)  # Convert to cents
    
    def __str__(self):
        return f"{self.name} - {self.price} {self.currency}"

    class Meta:
        ordering = ['-created_at']


class Order(models.Model):
    """Bonus model for combining multiple items"""
    items = models.ManyToManyField(Item, through='OrderItem')
    total_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    currency = models.CharField(max_length=3, default='USD')
    created_at = models.DateTimeField(auto_now_add=True)
    stripe_session_id = models.CharField(max_length=200, blank=True, null=True)
    
    def __str__(self):
        return f"Order #{self.id} - {self.total_amount} {self.currency}"

    def calculate_total(self):
        # Validate currency consistency
        order_items = self.orderitem_set.all()
        if order_items:
            first_currency = order_items[0].item.currency
            if not all(item.item.currency == first_currency for item in order_items):
                raise ValueError("All items in an order must have the same currency")
            self.currency = first_currency
        
        total = sum(order_item.item.price * order_item.quantity for order_item in order_items)
        
        # Apply discounts
        for discount in self.discounts.all():
            if discount.discount_type == 'percentage':
                total -= total * (discount.value / 100)
            else:
                total -= discount.value
        
        # Apply taxes - fix field reference bug
        for tax in self.taxes.all():
            if tax.tax_type == 'percentage':
                total += total * (tax.rate / 100)  # Use 'rate' field
            else:
                total += tax.amount  # Use 'amount' field
        
        self.total_amount = max(total, 0)
        self.save()
        return self.total_amount


class OrderItem(models.Model):
    """Through model for Order-Item relationship"""
    order = models.ForeignKey(Order, on_delete=models.CASCADE)
    item = models.ForeignKey(Item, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField(default=1)
    
    def __str__(self):
        return f"{self.item.name} x{self.quantity}"


class Discount(models.Model):
    """Bonus model for discounts"""
    DISCOUNT_TYPES = [
        ('percentage', 'Percentage'),
        ('fixed', 'Fixed Amount'),
    ]
    
    name = models.CharField(max_length=100)
    discount_type = models.CharField(max_length=10, choices=DISCOUNT_TYPES)
    value = models.DecimalField(max_digits=10, decimal_places=2)
    orders = models.ManyToManyField(Order, related_name='discounts', blank=True)
    
    def __str__(self):
        return f"{self.name} - {self.value}{'%' if self.discount_type == 'percentage' else ''}"


class Tax(models.Model):
    """Bonus model for taxes"""
    TAX_TYPES = [
        ('percentage', 'Percentage'),
        ('fixed', 'Fixed Amount'),
    ]
    
    name = models.CharField(max_length=100)
    tax_type = models.CharField(max_length=10, choices=TAX_TYPES)
    rate = models.DecimalField(max_digits=5, decimal_places=2, null=True, blank=True)  # For percentage
    amount = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)  # For fixed
    orders = models.ManyToManyField(Order, related_name='taxes', blank=True)
    
    def __str__(self):
        if self.tax_type == 'percentage':
            return f"{self.name} - {self.rate}%"
        return f"{self.name} - {self.amount}"
