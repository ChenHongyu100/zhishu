"""
清理重复的模型记录 - 只保留通用的厂商记录（如 zhipu, deepseek 等）
删除具体的模型名记录（如 glm-4.7, deepseek-chat 等）
"""
from django.core.management.base import BaseCommand
from document_processor.models import ModelCatalog, UserModelAllocation


class Command(BaseCommand):
    help = "清理重复的模型记录，只保留通用的厂商记录"

    def add_arguments(self, parser):
        parser.add_argument(
            '--dry-run',
            action='store_true',
            help='仅显示将要删除的记录，不实际删除',
        )

    def handle(self, *args, **options):
        dry_run = options['dry_run']

        # 定义应该保留的通用厂商记录
        VALID_MODEL_IDS = ['zhipu', 'deepseek', 'xfyun', 'moonshot', 'siliconflow', 'openai', 'openrouter']

        # 查找所有模型记录
        all_models = ModelCatalog.objects.all()
        
        self.stdout.write(f"\n当前所有模型记录 ({all_models.count()} 条):")
        for m in all_models:
            self.stdout.write(f"  - {m.model_id}: {m.name} (provider={m.provider}, is_visible={m.is_visible})")

        # 找出需要删除的记录（model_id 不在有效列表中）
        to_delete = all_models.exclude(model_id__in=VALID_MODEL_IDS)

        if not to_delete.exists():
            self.stdout.write(self.style.SUCCESS("\n✓ 没有发现重复记录，无需清理"))
            return

        self.stdout.write(f"\n发现 {to_delete.count()} 条重复记录:")
        for m in to_delete:
            self.stdout.write(f"  - {m.model_id}: {m.name} (provider={m.provider})")
            
            # 检查是否有用户分配记录
            allocations = UserModelAllocation.objects.filter(model_id=m.model_id)
            if allocations.exists():
                self.stdout.write(f"    关联 {allocations.count()} 条用户分配记录")

        if dry_run:
            self.stdout.write(self.style.WARNING("\n[DRY RUN] 以上记录将被删除（使用 --dry-run=False 执行实际删除）"))
            return

        # 执行删除
        deleted_count = 0
        allocation_deleted_count = 0

        for m in to_delete:
            # 删除相关的用户分配记录
            allocations = UserModelAllocation.objects.filter(model_id=m.model_id)
            alloc_count = allocations.count()
            if alloc_count > 0:
                allocations.delete()
                allocation_deleted_count += alloc_count
                self.stdout.write(f"  ✓ 删除 {alloc_count} 条用户分配记录: {m.model_id}")
            
            # 删除模型记录
            m.delete()
            deleted_count += 1
            self.stdout.write(self.style.SUCCESS(f"  ✓ 删除模型记录: {m.model_id} - {m.name}"))

        self.stdout.write(
            self.style.SUCCESS(
                f"\n清理完成: 删除 {deleted_count} 条模型记录，{allocation_deleted_count} 条用户分配记录"
            )
        )
