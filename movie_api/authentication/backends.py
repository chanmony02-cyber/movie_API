from django.contrib.auth import get_user_model
from django.contrib.auth.backends import ModelBackend

User = get_user_model()


class EmailOrUsernameBackend(ModelBackend):
    """
    Custom authentication backend that allows users to authenticate using
    either their email or username alongside their password.
    """

    def authenticate(self, request, username=None, password=None, **kwargs):
        """
        Authenticate using email or username + password.
        
        Args:
            request: The request object
            username: Can be either username or email
            password: The user's password
        
        Returns:
            User object if authentication succeeds, None otherwise
        """
        try:
            # Try to find user by username first, then by email
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            try:
                user = User.objects.get(email=username)
            except User.DoesNotExist:
                return None

        # Check password and return user if valid
        if user.check_password(password) and self.user_can_authenticate(user):
            return user
        return None

    def get_user(self, user_id):
        """
        Retrieve a user by ID.
        
        Args:
            user_id: The user's primary key
        
        Returns:
            User object or None
        """
        try:
            return User.objects.get(pk=user_id)
        except User.DoesNotExist:
            return None
