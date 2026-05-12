from django.core.management.base import BaseCommand
from django.db import transaction

from document_processor.models import ModelCatalog, UserModelAllocation


class Command(BaseCommand):
    help = "删除所有硅基流动(siliconflow)提供商的模型目录记录及相关用户分配"

    def add_arguments(self, parser):
        parser.add_argument(
            "--dry-run",
            action="store_true",
            help="只显示将要删除的内容，不实际执行删除",
        )

    def handle(self, *args, **options):
        dry_run = options.get("dry_run", False)

        # 查找所有硅基流动的模型
        siliconflow_models = ModelCatalog.objects.filter(provider="siliconflow")

        if not siliconflow_models.exists():
            self.stdout.write(self.style.WARNING("没有找到任何硅基流动(siliconflow)模型的记录"))
            return

        self.stdout.write(f"找到 {siliconflow_models.count()} 个硅基流动模型:")
        for model in siliconflow_models:
            self.stdout.write(f"  - {model.name} (model_id={model.model_id})")

            # 统计每个模型的用户分配数量
            allocation_count = UserModelAllocation.objects.filter(model_id=model.model_id).count()
            if allocation_count > 0:
                self.stdout.write(f"    关联用户分配: {allocation_count} 条")

        if dry_run:
            self.stdout.write(self.style.WARNING("\n--dry-run 模式，未执行实际删除"))
            return

        # 确认删除
        confirm = input("\n确认删除以上所有硅基流动模型记录？(yes/no): ")
        if confirm.lower() != "yes":
            self.stdout.write(self.style.WARNING("操作已取消"))
            return

        with transaction.atomic():
            # 删除相关的用户模型分配
            model_ids = list(siliconflow_models.values_list("model_id", flat=True))
            deleted_allocations = UserModelAllocation.objects.filter(model_id__in=model_ids).delete()
            allocation_count = deleted_allocations[0] if deleted_allocations else 0

            # 删除模型目录记录
            deleted_models = siliconflow_models.delete()
            model_count = deleted_models[0] if deleted_models else 0

        self.stdout.write(self.style.SUCCESS(f"\n删除完成:"))
        self.stdout.write(f"  - 删除模型目录记录: {model_count} 条")
        self.stdout.write(f"  - 删除用户模型分配: {allocation_count} 条")
