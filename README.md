# Django + Stripe Payment Integration

A Django web application that integrates with Stripe for payment processing, featuring item purchases and order management.

## Features

### Core Features
- **Item Model**: Items with name, description, price, and currency
- **GET /buy/{id}**: Creates Stripe checkout session for item payment
- **GET /item/{id}**: Displays item details with Stripe checkout button
- **Stripe Integration**: Secure payment processing using Stripe Checkout

### Bonus Features ✨
- **Docker Support**: Containerized application with Docker and docker-compose
- **Environment Variables**: Secure configuration using python-decouple
- **Django Admin**: Full admin interface for managing items, orders, discounts, and taxes
- **Order System**: Combine multiple items into orders with quantity support
- **Discount & Tax Models**: Apply discounts and taxes to orders
- **Multi-Currency Support**: Items can have different currencies (USD, EUR, etc.)
- **Modern UI**: Beautiful, responsive frontend with Stripe's design principles

## Quick Start

### Prerequisites
- Python 3.8+
- Stripe account (for API keys)

### Installation

1. **Clone the repository**
```bash
git clone <your-repo-url>
cd stripe_payment_integration
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Configure environment variables**
Create a `.env` file in the project root:
```env
DEBUG=True
SECRET_KEY=your-secret-key-here
STRIPE_PUBLISHABLE_KEY=pk_test_your_publishable_key_here
STRIPE_SECRET_KEY=sk_test_your_secret_key_here
ALLOWED_HOSTS=localhost,127.0.0.1
```

4. **Run migrations**
```bash
python manage.py migrate
```

5. **Create superuser**
```bash
python manage.py createsuperuser
```

6. **Start the development server**
```bash
python manage.py runserver
```

## Docker Setup

### Using Docker Compose (Recommended)

1. **Update environment variables in docker-compose.yml**
2. **Build and run**
```bash
docker-compose up --build
```

### Using Docker directly

```bash
docker build -t stripe-payment .
docker run -p 8000:8000 stripe-payment
```

## API Endpoints

### Core Endpoints
- `GET /item/{id}/` - Display item details with buy button
- `GET /buy/{id}/` - Create Stripe checkout session for item
- `GET /success/` - Payment success page

### Bonus Endpoints
- `GET /order/{id}/` - Display order details with buy button
- `GET /buy-order/{id}/` - Create Stripe checkout session for order
- `GET /admin/` - Django admin interface

## Usage Examples

### 1. View Item
```bash
curl -X GET http://localhost:8000/item/1/
```

### 2. Create Checkout Session
```bash
curl -X GET http://localhost:8000/buy/1/
```
Returns:
```json
{"id": "cs_test_..."}
```

## Setting Up Stripe

1. **Create a Stripe account** at https://stripe.com
2. **Get your API keys** from the Stripe Dashboard
3. **Use test keys** (they start with `pk_test_` and `sk_test_`)
4. **Update your .env file** with the keys

### Test Card Numbers
- **Success**: 4242424242424242
- **Decline**: 4000000000000002
- **Requires 3D Secure**: 4000002760003184

## Admin Interface

Access the Django admin at `/admin/` to:
- Create and manage items
- View and create orders
- Set up discounts and taxes
- Monitor payment sessions

### Default Admin Credentials
- **Username**: admin
- **Password**: (set during superuser creation)

## Project Structure

```
stripe_payment_integration/
├── payments/                 # Main Django app
│   ├── models.py            # Item, Order, Discount, Tax models
│   ├── views.py             # Stripe integration views
│   ├── admin.py             # Django admin configuration
│   ├── urls.py              # URL patterns
│   └── templates/           # HTML templates
├── stripe_payment/          # Django project settings
├── requirements.txt         # Python dependencies
├── Dockerfile              # Docker configuration
├── docker-compose.yml      # Docker Compose setup
├── .env                    # Environment variables
└── README.md               # This file
```

## Models

### Item
- `name`: Item name
- `description`: Item description
- `price`: Item price (decimal)
- `currency`: Currency code (default: USD)

### Order (Bonus)
- `items`: Many-to-many relationship with Items
- `total_amount`: Calculated total with discounts/taxes
- `currency`: Order currency
- `stripe_session_id`: Associated Stripe session

### Discount (Bonus)
- `name`: Discount name
- `discount_type`: 'percentage' or 'fixed'
- `value`: Discount value

### Tax (Bonus)
- `name`: Tax name
- `tax_type`: 'percentage' or 'fixed'
- `rate/amount`: Tax rate or fixed amount

## Security Features

- Environment variables for sensitive data
- CSRF protection
- Secure Stripe integration
- Input validation
- SQL injection protection (Django ORM)

## Deployment

The application is production-ready with:
- WhiteNoise for static file serving
- Gunicorn WSGI server
- Docker containerization
- Environment-based configuration

### Deployment Checklist
1. Set `DEBUG=False` in production
2. Use strong `SECRET_KEY`
3. Configure `ALLOWED_HOSTS`
4. Set up proper database (PostgreSQL recommended)
5. Configure static file serving
6. Set up SSL/HTTPS
7. Monitor with logging

## Testing

Test the integration with Stripe's test mode:
1. Use test API keys
2. Use test card numbers
3. Check Stripe Dashboard for test payments
4. Verify webhook handling (if implemented)

## Troubleshooting

### Common Issues

1. **Stripe keys not working**
   - Ensure you're using test keys in development
   - Check that keys are correctly set in .env file

2. **Static files not loading**
   - Run `python manage.py collectstatic`
   - Check STATIC_ROOT and STATIC_URL settings

3. **Database errors**
   - Run `python manage.py migrate`
   - Check database permissions

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

This project is created for educational/test purposes.

## Support

For questions or issues, please check:
- Django documentation: https://docs.djangoproject.com/
- Stripe documentation: https://stripe.com/docs
- Project issues on GitHub
