from django.db import models
from django.conf import settings

class Subscription(models.Model):
    PAYMENT_PROVIDERS = (
        ('stripe', 'Stripe'),
        ('paypal', 'PayPal'),
    )

    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    # Link to SubscriptionPlan for referential integrity and pricing
    plan = models.ForeignKey(
        'subscription.SubscriptionPlan',
        on_delete=models.SET_NULL,
        null=True,
        related_name='subscriptions',
    )
    payment_provider = models.CharField(max_length=10, choices=PAYMENT_PROVIDERS)
    subscription_id = models.CharField(max_length=100)  # ID from payment provider
    is_active = models.BooleanField(default=True)
    start_date = models.DateTimeField(auto_now_add=True)
    end_date = models.DateTimeField()
    
    def __str__(self):
        return f"{self.user.email} - {self.plan.name if self.plan else 'no-plan'}"

class Payment(models.Model):
    subscription = models.ForeignKey(Subscription, on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    payment_id = models.CharField(max_length=100, null=True, blank=True)  # Nullable for free subscriptions
    status = models.CharField(max_length=20)
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.subscription.user.email} - {self.amount}"


class SubscriptionPlan(models.Model):
    INTERVAL_CHOICES = (
        ('monthly', 'Monthly'),
        ('yearly', 'Yearly'),
    )

    name = models.CharField(max_length=64, unique=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    interval = models.CharField(max_length=10, choices=INTERVAL_CHOICES, default='monthly')
    description = models.TextField(blank=True)
    stripe_price_id = models.CharField(max_length=200, blank=True, null=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ('-price', 'name')

    def __str__(self):
        return f"{self.name} ({self.interval}) - {self.price}"
