#!/usr/bin/env python
"""检查用户和密码"""
import os
import sys
import django

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SECRET_KEY', 'django-insecure-temp-key-for-script')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from users.models import User
from django.contrib.auth import authenticate

# 检查用户是否存在
print("=" * 60)
print("检查用户数据库")
print("=" * 60)

users = User.objects.all()
print(f"\n数据库中共有 {users.count()} 个用户:")
for user in users:
    print(f"  - {user.username} (is_active={user.is_active})")

# 测试 test 用户
print("\n" + "=" * 60)
print("测试 test 用户登录")
print("=" * 60)

username = 'test'
password = '123.com'

try:
    user = User.objects.get(username=username)
    print(f"\n✅ 用户 '{username}' 存在")
    print(f"   is_active: {user.is_active}")
    print(f"   has_usable_password: {user.has_usable_password()}")
    
    # 测试密码
    if user.check_password(password):
        print(f"   ✅ 密码 '{password}' 正确")
    else:
        print(f"   ❌ 密码 '{password}' 错误")
        
    # 测试 authenticate
    auth_user = authenticate(username=username, password=password)
    if auth_user:
        print(f"   ✅ authenticate() 成功")
    else:
        print(f"   ❌ authenticate() 失败")
        
except User.DoesNotExist:
    print(f"\n❌ 用户 '{username}' 不存在")
    print("\n请运行以下命令创建用户:")
    print("   python manage.py bootstrap_fixed_users")

print("\n" + "=" * 60)
