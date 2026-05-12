#!/usr/bin/env python
"""
创建用户脚本

使用方法：
    python create_user.py

或者直接使用 Django 的 shell：
    python manage.py shell
    >>> from users.models import User
    >>> User.objects.create_user('username', 'email@example.com', 'password')
"""

import os
import sys
import django

# 设置 Django 环境
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SECRET_KEY', 'django-insecure-temp-key-for-script')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from users.models import User


def create_user():
    """交互式创建用户"""
    print("=" * 50)
    print("创建新用户")
    print("=" * 50)
    
    # 获取用户名
    while True:
        username = input("\n请输入用户名: ").strip()
        if not username:
            print("❌ 用户名不能为空")
            continue
        if User.objects.filter(username=username).exists():
            print(f"❌ 用户名 '{username}' 已存在")
            continue
        break
    
    # 获取密码
    while True:
        password = input("请输入密码: ").strip()
        password2 = input("请再次输入密码: ").strip()
        if password != password2:
            print("❌ 两次密码不一致")
            continue
        break
    
    # 是否为管理员
    is_staff = input("是否为管理员? (y/N): ").strip().lower() == 'y'
    is_superuser = False
    if is_staff:
        is_superuser = input("是否为超级管理员? (y/N): ").strip().lower() == 'y'
    
    # 创建用户
    try:
        user = User.objects.create_user(
            username=username,
            password=password
        )
        
        if is_staff:
            user.is_staff = True
        if is_superuser:
            user.is_superuser = True
        user.save()
        
        print("\n" + "=" * 50)
        print("✅ 用户创建成功！")
        print("=" * 50)
        print(f"用户名: {username}")
        print(f"管理员: {'是' if is_staff else '否'}")
        print(f"超级管理员: {'是' if is_superuser else '否'}")
        print("=" * 50)
        
    except Exception as e:
        print(f"\n❌ 创建用户失败: {e}")
        return False
    
    return True


def batch_create_users():
    """批量创建用户"""
    print("=" * 50)
    print("批量创建用户")
    print("=" * 50)
    print("\n格式: 用户名,密码")
    print("示例: zhangsan,Pass123456")
    print("输入 'done' 完成输入\n")
    
    users_data = []
    while True:
        line = input("请输入用户信息 (或输入 done): ").strip()
        if line.lower() == 'done':
            break
        if not line:
            continue
        
        parts = line.split(',')
        if len(parts) < 2:
            print("❌ 格式错误，需要: 用户名,密码")
            continue
        
        username = parts[0].strip()
        password = parts[1].strip()
        
        if not password:
            print(f"❌ 用户 {username} 的密码不能为空")
            continue
        
        users_data.append({
            'username': username,
            'password': password
        })
    
    if not users_data:
        print("没有要创建的用户")
        return
    
    print(f"\n准备创建 {len(users_data)} 个用户...")
    
    success_count = 0
    for data in users_data:
        try:
            if User.objects.filter(username=data['username']).exists():
                print(f"⚠️  用户 {data['username']} 已存在，跳过")
                continue
            
            user = User.objects.create_user(
                username=data['username'],
                password=data['password']
            )
            
            print(f"✅ 创建用户: {data['username']}")
            success_count += 1
            
        except Exception as e:
            print(f"❌ 创建用户 {data['username']} 失败: {e}")
    
    print(f"\n完成！成功创建 {success_count}/{len(users_data)} 个用户")


def list_users():
    """列出所有用户"""
    users = User.objects.all().order_by('-date_joined')
    
    if not users:
        print("\n暂无用户")
        return
    
    print("\n" + "=" * 80)
    print(f"{'ID':<6} {'用户名':<15} {'user_id':<40} {'管理员':<8} {'创建时间'}")
    print("=" * 80)
    
    for user in users:
        is_admin = "是" if user.is_staff else "否"
        created = user.date_joined.strftime('%Y-%m-%d')
        
        print(f"{user.id:<6} {user.username:<15} {str(user.user_id):<40} {is_admin:<8} {created}")
    
    print("=" * 80)
    print(f"共 {users.count()} 个用户\n")


def delete_user():
    """删除用户"""
    username = input("\n请输入要删除的用户名: ").strip()
    
    try:
        user = User.objects.get(username=username)
        
        print(f"\n用户信息:")
        print(f"  用户名: {user.username}")
        print(f"  user_id: {user.user_id}")
        print(f"  管理员: {'是' if user.is_staff else '否'}")
        
        confirm = input(f"\n确定要删除用户 '{username}' 吗? (yes/N): ").strip()
        if confirm.lower() == 'yes':
            user.delete()
            print(f"✅ 用户 '{username}' 已删除")
        else:
            print("❌ 取消删除")
            
    except User.DoesNotExist:
        print(f"❌ 用户 '{username}' 不存在")
    except Exception as e:
        print(f"❌ 删除失败: {e}")


def change_password():
    """修改用户密码"""
    username = input("\n请输入用户名: ").strip()
    
    try:
        user = User.objects.get(username=username)
        
        while True:
            password = input("请输入新密码: ").strip()
            password2 = input("请再次输入密码: ").strip()
            if password != password2:
                print("❌ 两次密码不一致")
                continue
            break
        
        user.set_password(password)
        user.save()
        print(f"✅ 用户 '{username}' 的密码已修改")
        
    except User.DoesNotExist:
        print(f"❌ 用户 '{username}' 不存在")
    except Exception as e:
        print(f"❌ 修改失败: {e}")


def main():
    """主菜单"""
    while True:
        print("\n" + "=" * 50)
        print("用户管理")
        print("=" * 50)
        print("1. 创建单个用户")
        print("2. 批量创建用户")
        print("3. 列出所有用户")
        print("4. 删除用户")
        print("5. 修改密码")
        print("0. 退出")
        print("=" * 50)
        
        choice = input("\n请选择操作 (0-5): ").strip()
        
        if choice == '1':
            create_user()
        elif choice == '2':
            batch_create_users()
        elif choice == '3':
            list_users()
        elif choice == '4':
            delete_user()
        elif choice == '5':
            change_password()
        elif choice == '0':
            print("\n再见！")
            break
        else:
            print("❌ 无效的选择")


if __name__ == '__main__':
    main()
