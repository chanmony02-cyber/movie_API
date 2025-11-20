from decimal import Decimal

from django.db import transaction
from django.utils import timezone
from rest_framework import permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from movie_api.authentication.serializers import UserSerializer

from .models import Payment, Subscription
from .serializers import SubscriptionSerializer
from .models import SubscriptionPlan
from .serializers import SubscriptionPlanSerializer

class SubscriptionViewSet(viewsets.ModelViewSet):
    queryset = Subscription.objects.all()
    serializer_class = SubscriptionSerializer
    permission_classes = [permissions.IsAuthenticated]

    def list(self, request, *args, **kwargs):
        try:
            subscription = Subscription.objects.filter(
                user=request.user
            ).order_by('-start_date').first()

            if not subscription:
                return Response({'success': True, 'data': None})

            data = self._build_subscription_payload(subscription)
            return Response({'success': True, 'data': data})
        except Exception as exc:
            return Response(
                {'success': False, 'error': str(exc)},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR,
            )

    def _build_subscription_payload(self, subscription: Subscription) -> dict:
        latest_payment = (
            Payment.objects.filter(subscription=subscription)
            .order_by('-created_at')
            .first()
        )

        payload = {
            'plan': {
                'id': subscription.plan.id if subscription.plan else None,
                'name': subscription.plan.name if subscription.plan else None,
                'price': str(subscription.plan.price) if subscription.plan else None,
                'interval': subscription.plan.interval if subscription.plan else None,
            },
            'status': 'active' if subscription.is_active else 'inactive',
            'payment_provider': subscription.payment_provider,
            'subscription_id': subscription.subscription_id,
            'starts_at': subscription.start_date.isoformat()
            if subscription.start_date
            else None,
            'expires_at': subscription.end_date.isoformat()
            if subscription.end_date
            else None,
        }

        if latest_payment:
            payload['latest_payment'] = {
                'amount': str(latest_payment.amount),
                'payment_id': latest_payment.payment_id,
                'status': latest_payment.status,
                'created_at': latest_payment.created_at.isoformat(),
            }

        return payload

    @action(detail=False, methods=['post'], url_path='create-subscription')
    def create_subscription(self, request):
        plan_name = request.data.get('plan') or request.data.get('subscription_type')
        stripe_session_id = request.data.get('stripe_session_id')
        stripe_subscription_id = request.data.get('stripe_subscription_id')

        # Resolve plan from DB
        plan_obj = SubscriptionPlan.objects.filter(name__iexact=plan_name, is_active=True).first()
        if not plan_obj:
            return Response(
                {'success': False, 'error': 'Invalid plan selected.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        # If plan is paid, require stripe session/subscription id
        if plan_obj.price and plan_obj.price > 0 and not (stripe_session_id or stripe_subscription_id):
            return Response(
                {
                    'success': False,
                    'error': 'Payment information is required for the selected plan.',
                },
                status=status.HTTP_400_BAD_REQUEST,
            )

        now = timezone.now()
        renewal_period = timezone.timedelta(days=30)
        subscription_identifier = (
            stripe_subscription_id
            or stripe_session_id
            or f'{plan_obj.name}_{int(now.timestamp())}'
        )
        # Generate payment_id for free subscriptions if not provided
        payment_identifier = stripe_subscription_id or stripe_session_id or f'free_{plan_obj.name}_{int(now.timestamp())}'

        try:
            with transaction.atomic():
                subscription, _created = Subscription.objects.update_or_create(
                    user=request.user,
                    defaults={
                        'plan': plan_obj,
                        'payment_provider': 'stripe',
                        'subscription_id': subscription_identifier,
                        'is_active': True,
                        'end_date': now + renewal_period,
                    },
                )

                # Create payment record using DB price
                amount = plan_obj.price
                Payment.objects.update_or_create(
                    payment_id=payment_identifier,
                    defaults={
                        'subscription': subscription,
                        'amount': amount,
                        'status': 'completed',
                    },
                )

                user = request.user
                plan_name_lower = plan_obj.name.lower()
                if user.user_type != plan_name_lower:
                    user.user_type = plan_name_lower
                    user.save(update_fields=['user_type'])

            data = self._build_subscription_payload(subscription)
            user_data = UserSerializer(request.user).data
            message = f"{plan_obj.name.capitalize()} plan activated"

            return Response(
                {
                    'success': True,
                    'message': message,
                    'data': data,
                    'user': user_data,
                }
            )
        except Exception as exc:
            return Response(
                {'success': False, 'error': str(exc)},
                status=status.HTTP_400_BAD_REQUEST,
            )


    @action(detail=False, methods=['post'], url_path='cancel-subscription')
    def cancel_subscription(self, request):
        try:
            subscription = Subscription.objects.get(user=request.user, is_active=True)
            subscription.is_active = False
            subscription.end_date = timezone.now()
            subscription.save(update_fields=['is_active', 'end_date'])

            user = request.user
            if user.user_type != 'basic':
                user.user_type = 'basic'
                user.save(update_fields=['user_type'])

            data = self._build_subscription_payload(subscription)
            user_data = UserSerializer(user).data

            return Response(
                {
                    'success': True,
                    'message': 'Subscription cancelled successfully',
                    'data': data,
                    'user': user_data,
                }
            )
        except Subscription.DoesNotExist:
            return Response(
                {'success': False, 'error': 'No active subscription found'},
                status=status.HTTP_404_NOT_FOUND,
            )
        except Exception as exc:
            return Response(
                {'success': False, 'error': str(exc)},
                status=status.HTTP_400_BAD_REQUEST,
            )


class SubscriptionPlanViewSet(viewsets.ModelViewSet):
    """Public endpoint to list subscription plans. Admins can create/update/delete."""
    queryset = SubscriptionPlan.objects.all()
    serializer_class = SubscriptionPlanSerializer

    def get_permissions(self):
        # Allow anyone to list/retrieve plans, but only admins can modify
        if self.action in ['create', 'update', 'partial_update', 'destroy']:
            permission_classes = [permissions.IsAdminUser]
        else:
            permission_classes = [permissions.AllowAny]
        return [p() for p in permission_classes]
