"""
为超级管理员分配所有可见模型
"""
from django.core.management.base import BaseCommand
from django.contrib.auth import get_user_model
from document_processor.models import ModelCatalog, UserModelAllocation

User = get_user_model()


class Command(BaseCommand):
    help = "为超级管理员分配所有可见模型"

    def add_arguments(self, parser):
        parser.add_argument(
            '--username',
            type=str,
            help='超级管理员用户名（默认：caihd）',
            default='caihd'
        )

    def handle(self, *args, **options):
        username = options['username']

        try:
            user = User.objects.get(username=username)
        except User.DoesNotExist:
            self.stdout.write(
                self.style.ERROR(f"✗ 用户不存在: {username}")
            )
            return

        if not user.is_superuser:
            self.stdout.write(
                self.style.ERROR(f"✗ 用户 {username} 不是超级管理员")
            )
            return

        # 获取所有可见模型
        visible_models = ModelCatalog.objects.filter(is_visible=True)

        if not visible_models.exists():
            self.stdout.write(
                self.style.WARNING("⚠ 没有可见的模型，请先运行 sync_model_catalog 命令")
            )
            return

        created_count = 0
        skipped_count = 0

        for model in visible_models:
            allocation, created = UserModelAllocation.objects.get_or_create(
                user=user,
                model_id=model.model_id,
                defaults={'assigned_by': user}
            )

            if created:
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f"✓ 分配模型: {model.model_id} - {model.name}")
                )
            else:
                skipped_count += 1
                self.stdout.write(
                    self.style.WARNING(f"→ 已分配: {model.model_id} - {model.name}")
                )

        self.stdout.write(
            self.style.SUCCESS(
                f"\n分配完成: 新增 {created_count} 条，跳过 {skipped_count} 条"
            )
        )
