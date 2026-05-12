#!/usr/bin/env python
"""
安全的用户初始化脚本
从外部配置文件读取用户信息，不在代码中硬编码密码
"""

import os
import sys
import json
import django

# 设置 Django 环境
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SECRET_KEY', 'django-insecure-temp-key-for-script')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from users.models import User


def load_users_config():
    """从配置文件加载用户信息"""
    config_file = os.path.join(os.path.dirname(__file__), 'users_config.json')
    
    if not os.path.exists(config_file):
        print("❌ 配置文件不存在: users_config.json")
        print("\n请按以下步骤操作:")
        print("1. 复制 users_config.json.example 为 users_config.json")
        print("2. 编辑 users_config.json，填入真实的用户信息")
        print("3. 重新运行此脚本")
        sys.exit(1)
    
    try:
        with open(config_file, 'r', encoding='utf-8') as f:
            config = json.load(f)
        return config.get('users', [])
    except json.JSONDecodeError as e:
        print(f"❌ 配置文件格式错误: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ 读取配置文件失败: {e}")
        sys.exit(1)


def create_users():
    """批量创建用户"""
    users_data = load_users_config()
    
    if not users_data:
        print("❌ 配置文件中没有用户数据")
        return
    
    print("=" * 60)
    print("开始创建用户账号")
    print("=" * 60)
    
    success_count = 0
    skip_count = 0
    error_count = 0
    
    for user_data in users_data:
        username = user_data.get('username')
        password = user_data.get('password')
        email = user_data.get('email', f"{username}@example.com")
        first_name = user_data.get('first_name', '')
        last_name = user_data.get('last_name', '')
        
        if not username or not password:
            print(f"⚠️  跳过无效的用户数据: {user_data}")
            error_count += 1
            continue
        
        try:
            # 检查用户是否已存在
            if User.objects.filter(username=username).exists():
                print(f"⚠️  用户 {username} 已存在，跳过")
                skip_count += 1
                continue
            
            # 创建用户
            user = User.objects.create_user(
                username=username,
                email=email,
                password=password,
                first_name=first_name,
                last_name=last_name
            )
            
            print(f"✅ 创建用户: {username}")
            success_count += 1
            
        except Exception as e:
            print(f"❌ 创建用户 {username} 失败: {e}")
            error_count += 1
    
    print("\n" + "=" * 60)
    print("创建完成！")
    print(f"成功: {success_count} 个")
    print(f"跳过: {skip_count} 个")
    print(f"失败: {error_count} 个")
    print("=" * 60)


def list_users():
    """列出所有用户"""
    users = User.objects.all().order_by('username')
    
    print("\n" + "=" * 60)
    print("当前系统用户列表")
    print("=" * 60)
    print(f"{'用户名':<15} {'邮箱':<30} {'创建时间'}")
    print("-" * 60)
    
    for user in users:
        created = user.date_joined.strftime('%Y-%m-%d %H:%M')
        print(f"{user.username:<15} {user.email:<30} {created}")
    
    print("-" * 60)
    print(f"共 {users.count()} 个用户")
    print("=" * 60)


def reset_passwords():
    """重置配置文件中用户的密码"""
    users_data = load_users_config()
    
    if not users_data:
        print("❌ 配置文件中没有用户数据")
        return
    
    print("=" * 60)
    print("重置用户密码")
    print("=" * 60)
    
    success_count = 0
    
    for user_data in users_data:
        username = user_data.get('username')
        password = user_data.get('password')
        
        if not username or not password:
            continue
        
        try:
            user = User.objects.get(username=username)
            user.set_password(password)
            user.save()
            print(f"✅ 重置密码: {username}")
            success_count += 1
        except User.DoesNotExist:
            print(f"⚠️  用户 {username} 不存在")
        except Exception as e:
            print(f"❌ 重置失败 {username}: {e}")
    
    print(f"\n成功重置 {success_count} 个用户的密码")


def main():
    """主函数"""
    if len(sys.argv) > 1:
        command = sys.argv[1]
        if command == 'create':
            create_users()
        elif command == 'list':
            list_users()
        elif command == 'reset':
            reset_passwords()
        else:
            print(f"未知命令: {command}")
            print("可用命令: create, list, reset")
    else:
        # 默认创建用户
        create_users()
        print("\n")
        list_users()


if __name__ == '__main__':
    main()
