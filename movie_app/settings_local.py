AUTH_USER_MODEL = 'authentication.CustomUser'

# CORS settings
CORS_ALLOW_ALL_ORIGINS = True  # For development only
CORS_ALLOWED_ORIGINS = [
    "http://localhost:3000",  # Flutter web app
]

# Rest Framework settings
REST_FRAMEWORK = {
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.IsAuthenticated',
    ],
}

# Email settings (configure with your email provider)
EMAIL_BACKEND = 'django.core.mail.backends.smtp.EmailBackend'
EMAIL_HOST = 'smtp.gmail.com'
EMAIL_PORT = 587
EMAIL_USE_TLS = True
# EMAIL_HOST_USER = 'your-email@gmail.com'  # Replace with your email
# EMAIL_HOST_PASSWORD = 'your-app-specific-password'  # Replace with your password
# DEFAULT_FROM_EMAIL = EMAIL_HOST_USER
EMAIL_HOST_USER = "oomylove41@gmail.com"
EMAIL_HOST_PASSWORD = "rbap mgha mtph rzzt"
DEFAULT_FROM_EMAIL = "Admin ST5"

# Payment settings (Test Mode)
STRIPE_SECRET_KEY = 'test_key'  # Dummy key for testing
STRIPE_PRICE_ID = 'test_price'  # Dummy price ID for testing
PAYPAL_MODE = 'test'  # Test mode
PAYPAL_CLIENT_ID = 'test'  # Dummy client ID for testing
PAYPAL_CLIENT_SECRET = 'test'  # Dummy secret for testing


# Set this to True to bypass actual payment processing
BYPASS_PAYMENT = True

# Frontend URL for redirects
FRONTEND_URL = 'http://localhost:3000'