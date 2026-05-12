#!/usr/bin/env python
"""给用户分配模型权限"""
import os
import sys
import django

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SECRET_KEY', 'django-insecure-temp-key-for-script')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from users.models import User
from document_processor.models import ModelCatalog, UserModelAllocation

print("=" * 60)
print("给用户分配模型权限")
print("=" * 60)

# 列出所有可用模型
print("\n可用模型列表:")
models = ModelCatalog.objects.filter(is_visible=True).order_by('sort_order', 'model_id')
for i, model in enumerate(models, 1):
    print(f"  {i}. {model.name} ({model.model_id}) - {model.provider}")

if not models.exists():
    print("\n❌ 没有可用的模型")
    print("请先在配置页面添加模型")
    sys.exit(1)

# 列出所有用户
print("\n用户列表:")
users = User.objects.all().order_by('username')
for i, user in enumerate(users, 1):
    is_super = " [超级管理员]" if user.is_superuser else ""
    print(f"  {i}. {user.username}{is_super}")

print("\n" + "=" * 60)

# 获取用户名
username = input("请输入用户名 (或输入 'all' 给所有用户分配): ").strip()

if username.lower() == 'all':
    target_users = list(users)
    print(f"\n将给 {len(target_users)} 个用户分配模型")
else:
    try:
        target_user = User.objects.get(username=username)
        target_users = [target_user]
    except User.DoesNotExist:
        print(f"\n❌ 用户 '{username}' 不存在")
        sys.exit(1)

# 选择要分配的模型
print("\n选择要分配的模型:")
print("  1. 分配所有模型")
print("  2. 选择特定模型")
choice = input("请选择 (1/2): ").strip()

if choice == '1':
    selected_models = list(models)
elif choice == '2':
    model_ids = input("请输入模型ID (用逗号分隔): ").strip()
    model_id_list = [mid.strip() for mid in model_ids.split(',')]
    selected_models = models.filter(model_id__in=model_id_list)
    if not selected_models.exists():
        print("\n❌ 没有找到匹配的模型")
        sys.exit(1)
else:
    print("\n❌ 无效的选择")
    sys.exit(1)

# 执行分配
print("\n" + "=" * 60)
print("开始分配模型...")
print("=" * 60)

success_count = 0
skip_count = 0

for user in target_users:
    print(f"\n处理用户: {user.username}")
    
    for model in selected_models:
        allocation, created = UserModelAllocation.objects.get_or_create(
            user=user,
            model_id=model.model_id,
            defaults={'assigned_by': None}
        )
        
        if created:
            print(f"  ✅ 分配模型: {model.name}")
            success_count += 1
        else:
            print(f"  ⚠️  已分配: {model.name}")
            skip_count += 1

print("\n" + "=" * 60)
print("分配完成！")
print(f"成功: {success_count} 个")
print(f"跳过: {skip_count} 个")
print("=" * 60)

# 显示用户当前的模型分配
if len(target_users) == 1:
    user = target_users[0]
    print(f"\n用户 '{user.username}' 当前可用的模型:")
    allocations = UserModelAllocation.objects.filter(user=user).select_related('assigned_by')
    for alloc in allocations:
        try:
            model = ModelCatalog.objects.get(model_id=alloc.model_id)
            print(f"  - {model.name} ({model.model_id})")
        except ModelCatalog.DoesNotExist:
            print(f"  - {alloc.model_id} (模型不存在)")
