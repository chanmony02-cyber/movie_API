from rest_framework import viewsets, permissions, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.contrib.auth import get_user_model
from django.core.mail import send_mail
import logging
from django.conf import settings
from django.utils import timezone
from datetime import timedelta
from .serializers import UserSerializer
from .models import OTP
import jwt
import datetime
from rest_framework_simplejwt.tokens import RefreshToken

User = get_user_model()

class AuthViewSet(viewsets.ModelViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [permissions.AllowAny]

    @action(detail=False, methods=['post'])
    def register(self, request):
        serializer = self.get_serializer(data=request.data)
        if serializer.is_valid():
            user = serializer.save()
            
            # Generate OTP
            otp_code = OTP.generate_code()
            OTP.objects.create(user=user, code=otp_code)
            
            # Send OTP via email
            logger = logging.getLogger(__name__)
            email_sent = True
            try:
                send_mail(
                    'Verify your email - OTP Code',
                    f'Your OTP verification code is: {otp_code}\n\nThis code will expire in 10 minutes.\n\nPlease enter this code to verify your email address.',
                    settings.DEFAULT_FROM_EMAIL,
                    [user.email],
                    fail_silently=False,
                )
            except Exception as e:
                # Log the exception and continue — user account and OTP were created
                logger.exception('Failed to send registration OTP email')
                email_sent = False

            resp = {
                'message': 'Registration successful!'+ (" OTP email failed to send." if not email_sent else " Please check your email for OTP code."),
                'email': user.email,
                'email_sent': email_sent,
            }
            return Response(resp, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['post'], url_path='verify-email')
    def verify_email(self, request):
        email = request.data.get('email')
        otp_code = request.data.get('otp_code') or request.data.get('verification_code')
        
        if not email or not otp_code:
            return Response(
                {'error': 'Email and OTP code are required'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            user = User.objects.get(email=email)
            
            # Find the most recent unused OTP for this user
            otp = OTP.objects.filter(
                user=user, 
                code=otp_code, 
                is_used=False
            ).order_by('-created_at').first()
            
            if not otp:
                return Response(
                    {'error': 'Invalid OTP code'}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            if otp.is_expired():
                return Response(
                    {'error': 'OTP code has expired. Please request a new one.'}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Mark OTP as used and verify user
            otp.is_used = True
            otp.save()
            user.is_verified = True
            user.save()
            
            return Response({'message': 'Email verified successfully'})
        except User.DoesNotExist:
            return Response(
                {'error': 'User not found'}, 
                status=status.HTTP_404_NOT_FOUND
            )
    
    @action(detail=False, methods=['post'], url_path='resend-otp')
    def resend_otp(self, request):
        email = request.data.get('email')
        
        if not email:
            return Response(
                {'error': 'Email is required'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            user = User.objects.get(email=email)
            
            # Check if user is already verified
            if user.is_verified:
                return Response(
                    {'error': 'Email is already verified'}, 
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # Check rate limiting - use settings.PASSWORD_RESET_OTP_COOLDOWN_SECONDS
            cooldown = getattr(settings, 'PASSWORD_RESET_OTP_COOLDOWN_SECONDS', 60)
            latest_otp = OTP.objects.filter(user=user).order_by('-created_at').first()
            if latest_otp and (timezone.now() - latest_otp.created_at).total_seconds() < cooldown:
                # compute seconds remaining
                seconds_left = int(cooldown - (timezone.now() - latest_otp.created_at).total_seconds())
                return Response(
                    {'error': f'Please wait {seconds_left} seconds before requesting a new OTP'}, 
                    status=status.HTTP_429_TOO_MANY_REQUESTS,
                    headers={'Retry-After': str(seconds_left)}
                )
            
            # Generate new OTP
            otp_code = OTP.generate_code()
            OTP.objects.create(user=user, code=otp_code)
            logger = logging.getLogger(__name__)
            email_sent = True
            try:
                send_mail(
                    'Verify your email - OTP Code',
                    f'Your OTP verification code is: {otp_code}\n\nThis code will expire in 10 minutes.\n\nPlease enter this code to verify your email address.',
                    settings.DEFAULT_FROM_EMAIL,
                    [user.email],
                    fail_silently=False,
                )
            except Exception:
                logger.exception('Failed to resend OTP email')
                email_sent = False

            return Response({
                'message': 'OTP code has been resent to your email' if email_sent else 'OTP created but failed to send via email',
                'email': user.email,
                'email_sent': email_sent,
            })
        except User.DoesNotExist:
            return Response(
                {'error': 'User not found'}, 
                status=status.HTTP_404_NOT_FOUND
            )

    @action(detail=False, methods=['post'])
    def login(self, request):
        email_or_username = request.data.get('email') or request.data.get('username')
        password = request.data.get('password')
        
        if not email_or_username or not password:
            return Response(
                {'error': 'Email/username and password are required'}, 
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            # Try to find user by email first, then by username
            try:
                user = User.objects.get(email=email_or_username)
            except User.DoesNotExist:
                user = User.objects.get(username=email_or_username)
            
            if user.check_password(password):
                if user.is_disabled:
                    return Response({'error': 'Account is disabled'}, status=status.HTTP_403_FORBIDDEN)
                # Superusers can bypass email verification
                if not user.is_verified and not user.is_superuser:
                    return Response({'error': 'Please verify your email first'}, status=status.HTTP_403_FORBIDDEN)
                
                # Issue SimpleJWT tokens so DRF can authenticate them
                refresh = RefreshToken.for_user(user)
                return Response({
                    'access': str(refresh.access_token),
                    'refresh': str(refresh),
                    'user': UserSerializer(user).data,
                })
            return Response({'error': 'Invalid credentials'}, status=status.HTTP_400_BAD_REQUEST)
        except User.DoesNotExist:
            return Response({'error': 'Invalid credentials'}, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['post'], url_path='forgot-password')
    def forgot_password(self, request):
        email = request.data.get('email')
        try:
            user = User.objects.get(email=email)

            # Rate limit: don't allow creating many OTPs in short time
            cooldown = getattr(settings, 'PASSWORD_RESET_OTP_COOLDOWN_SECONDS', 60)
            latest_otp = OTP.objects.filter(user=user).order_by('-created_at').first()
            if latest_otp and (timezone.now() - latest_otp.created_at).total_seconds() < cooldown:
                seconds_left = int(cooldown - (timezone.now() - latest_otp.created_at).total_seconds())
                return Response({'error': f'Please wait {seconds_left} seconds before requesting a new OTP'}, status=status.HTTP_429_TOO_MANY_REQUESTS, headers={'Retry-After': str(seconds_left)})

            # Create OTP for password reset
            otp_code = OTP.generate_code()
            OTP.objects.create(user=user, code=otp_code)

            # Send OTP via email
            logger = logging.getLogger(__name__)
            email_sent = True
            try:
                send_mail(
                    'Reset your password - OTP Code',
                    f'Your password reset OTP code is: {otp_code}\n\nThis code will expire in 10 minutes. Use this code to set a new password in the app.',
                    settings.DEFAULT_FROM_EMAIL,
                    [email],
                    fail_silently=False,
                )
            except Exception:
                logger.exception('Failed to send password reset OTP email')
                email_sent = False

            if email_sent:
                return Response({'message': 'Password reset OTP sent', 'email_sent': True})
            return Response({'message': 'Password reset OTP created but failed to send email', 'email_sent': False}, status=status.HTTP_200_OK)
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=False, methods=['post'], url_path='reset-password')
    def reset_password(self, request):
        # New flow: accept email + otp_code + new_password (no link)
        email = request.data.get('email')
        otp_code = request.data.get('otp_code') or request.data.get('verification_code')
        new_password = request.data.get('new_password') or request.data.get('password')

        if not email or not otp_code or not new_password:
            return Response({'error': 'Email, OTP code and new password are required'}, status=status.HTTP_400_BAD_REQUEST)

        try:
            user = User.objects.get(email=email)

            otp = OTP.objects.filter(user=user, code=otp_code, is_used=False).order_by('-created_at').first()
            if not otp:
                return Response({'error': 'Invalid OTP code'}, status=status.HTTP_400_BAD_REQUEST)

            if otp.is_expired():
                return Response({'error': 'OTP code has expired. Please request a new one.'}, status=status.HTTP_400_BAD_REQUEST)

            # Mark OTP used and reset password
            otp.is_used = True
            otp.save()
            user.set_password(new_password)
            user.save()
            return Response({'message': 'Password reset successfully'})
        except User.DoesNotExist:
            return Response({'error': 'User not found'}, status=status.HTTP_404_NOT_FOUND)

    @action(detail=True, methods=['post'], permission_classes=[permissions.IsAdminUser])
    def toggle_disable(self, request, pk=None):
        user = self.get_object()
        user.is_disabled = not user.is_disabled
        user.save()
        return Response({'status': 'user disabled' if user.is_disabled else 'user enabled'})
