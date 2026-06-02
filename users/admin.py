from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import User

@admin.register(User)
class CustomUserAdmin(BaseUserAdmin):
    list_display = ('username', 'email', 'role', 'is_staff', 'is_active')
    list_filter = ('role', 'is_staff', 'is_active')
    search_fields = ('username', 'email')
    
    # اضافه کردن فیلدهای سفارشی به صفحه ویرایش کاربر
    fieldsets = BaseUserAdmin.fieldsets + (
        ('اطلاعات اضافی', {'fields': ('role', 'bio', 'profile_picture')}),
    )
    
    # اضافه کردن فیلدهای سفارشی به صفحه افزودن کاربر جدید
    add_fieldsets = BaseUserAdmin.add_fieldsets + (
        ('اطلاعات اضافی', {'fields': ('role', 'bio', 'profile_picture')}),
    )