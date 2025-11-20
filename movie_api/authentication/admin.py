# from django.contrib import admin
# from .models import CustomUser


# admin.site.register(CustomUser)


# ============================
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import CustomUser, OTP


@admin.register(CustomUser)
class CustomUserAdmin(UserAdmin):
    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Personal info', {'fields': ('username', 'first_name', 'last_name')}),
        ('Permissions', {'fields': ('is_disabled', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Important dates', {'fields': ('last_login', 'date_joined')}),
    )   
    list_display = (
        'email', 'username', 'user_type', 'is_verified', 'is_disabled',
        'is_staff', 'is_superuser', 'last_login', 'date_joined',
    )
    list_filter = (
        'user_type', 'is_superuser',
    )
    search_fields = ('email', 'username')
    ordering = ('-date_joined',)

@admin.register(OTP)
class OTPAdmin(admin.ModelAdmin):
    list_display = ('user', 'code', 'created_at', 'is_used')
    list_filter = ('is_used', 'created_at')
    search_fields = ('user__email', 'code')
    readonly_fields = ('created_at',)