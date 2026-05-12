from django.contrib import admin
from .models import User


@admin.register(User)
class UserAdmin(admin.ModelAdmin):
    """用户管理"""
    @admin.display(description='是否为超级管理员', ordering='is_superuser')
    def is_superuser_flag(self, obj):
        return 1 if obj.is_superuser else 0

    list_display = ['user_id', 'username', 'is_active', 'is_staff', 'is_superuser_flag', 'date_joined', 'last_login']
    list_filter = ['is_active', 'is_staff', 'is_superuser']
    search_fields = ['username', 'user_id']
    readonly_fields = ['user_id', 'date_joined', 'last_login']
    
    fieldsets = (
        ('基本信息', {
            'fields': ('user_id', 'username')
        }),
        ('权限设置', {
            'fields': ('is_active', 'is_staff', 'is_superuser')
        }),
        ('时间信息', {
            'fields': ('date_joined', 'last_login')
        }),
    )
