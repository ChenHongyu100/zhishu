from django.core.management.base import BaseCommand
from django.db import transaction

from users.models import User


class Command(BaseCommand):
    help = "Create/update the fixed set of users and enforce caihd and admin as the only superusers."

    def handle(self, *args, **options):
        # 普通用户
        normal_users = ["chenhy", "yangsm", "tengzr", "changz", "zhangwj", "chuxh", "test"]
        # 超级管理员
        superusers = ["caihd", "admin"]
        password = "123.com"

        with transaction.atomic():
            # 创建超级管理员
            for username in superusers:
                user, created = User.objects.get_or_create(username=username)
                user.set_password(password)
                user.is_active = True
                user.is_staff = True
                user.is_superuser = True
                user.save()
                self.stdout.write(
                    self.style.SUCCESS(f"{'CREATED' if created else 'UPDATED'} superuser={username}")
                )

            # 创建普通用户
            for username in normal_users:
                user, created = User.objects.get_or_create(username=username)
                user.set_password(password)
                user.is_active = True
                user.is_staff = False
                user.is_superuser = False
                user.save()
                self.stdout.write(
                    self.style.SUCCESS(f"{'CREATED' if created else 'UPDATED'} user={username}")
                )

            # 移除其他超级管理员权限
            allowed_superusers = User.objects.filter(username__in=superusers)
            others = User.objects.exclude(username__in=superusers).filter(is_superuser=True)
            if others.exists():
                others.update(is_superuser=False, is_staff=False)
                self.stdout.write(
                    self.style.WARNING(f"DEMOTED other superusers={others.count()}")
                )

            self.stdout.write(self.style.SUCCESS(f"Total users: {User.objects.count()}"))
