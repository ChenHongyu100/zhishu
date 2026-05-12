"""
同步模型目录 - 确保所有支持的厂商都在 ModelCatalog 中有记录
"""
from django.core.management.base import BaseCommand
from document_processor.models import ModelCatalog


class Command(BaseCommand):
    help = "同步模型目录，确保所有支持的厂商都在 ModelCatalog 中有记录"

    def handle(self, *args, **options):
        # 定义所有支持的模型（不包括纯厂商）
        PROVIDERS = [
            {
                "model_id": "zhipu",
                "name": "智谱 GLM-4",
                "provider": "zhipu",
                "icon": "zhipu",
                "description": "智谱AI大模型，适合中文对话",
                "sort_order": 10,
                "is_visible": True,
            },
            {
                "model_id": "xfyun",
                "name": "讯飞星火",
                "provider": "xfyun",
                "icon": "xfyun",
                "description": "科大讯飞星火认知大模型",
                "sort_order": 20,
                "is_visible": True,
            },
            {
                "model_id": "moonshot",
                "name": "Moonshot AI",
                "provider": "moonshot",
                "icon": "moonshot",
                "description": "Kimi 智能助手，擅长长文本理解",
                "sort_order": 30,
                "is_visible": True,
            },
            {
                "model_id": "deepseek",
                "name": "DeepSeek",
                "provider": "deepseek",
                "icon": "deepseek",
                "description": "DeepSeek 推理模型，支持深度思考",
                "sort_order": 40,
                "is_visible": True,
            },
        ]

        created_count = 0
        updated_count = 0

        for provider in PROVIDERS:
            obj, created = ModelCatalog.objects.update_or_create(
                model_id=provider["model_id"],
                defaults={
                    "name": provider["name"],
                    "provider": provider["provider"],
                    "icon": provider["icon"],
                    "description": provider["description"],
                    "sort_order": provider["sort_order"],
                    # 注意：不更新 is_visible，保留用户的设置
                },
            )
            if created:
                obj.is_visible = provider["is_visible"]
                obj.save(update_fields=["is_visible"])
                created_count += 1
                self.stdout.write(
                    self.style.SUCCESS(f"✓ 创建模型目录: {obj.model_id} - {obj.name}")
                )
            else:
                updated_count += 1
                self.stdout.write(
                    self.style.WARNING(f"→ 更新模型目录: {obj.model_id} - {obj.name}")
                )

        self.stdout.write(
            self.style.SUCCESS(
                f"\n同步完成: 创建 {created_count} 条，更新 {updated_count} 条"
            )
        )
