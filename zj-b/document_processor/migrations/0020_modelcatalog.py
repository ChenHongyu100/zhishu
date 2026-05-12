from django.db import migrations, models
import django.utils.timezone


DEFAULT_MODELS = [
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
        "name": "DeepSeek R1",
        "provider": "deepseek",
        "icon": "deepseek",
        "description": "DeepSeek R1 推理模型，支持深度思考",
        "sort_order": 40,
        "is_visible": True,
    },
]


def seed_model_catalog(apps, schema_editor):
    ModelCatalog = apps.get_model("document_processor", "ModelCatalog")
    for item in DEFAULT_MODELS:
        ModelCatalog.objects.update_or_create(
            model_id=item["model_id"],
            defaults={
                "name": item["name"],
                "provider": item["provider"],
                "icon": item["icon"],
                "description": item["description"],
                "sort_order": item["sort_order"],
                "is_visible": item["is_visible"],
            },
        )


def unseed_model_catalog(apps, schema_editor):
    ModelCatalog = apps.get_model("document_processor", "ModelCatalog")
    ids = [item["model_id"] for item in DEFAULT_MODELS]
    ModelCatalog.objects.filter(model_id__in=ids).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("document_processor", "0019_alter_modelconfig_provider"),
    ]

    operations = [
        migrations.CreateModel(
            name="ModelCatalog",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("model_id", models.CharField(max_length=64, unique=True, verbose_name="模型ID")),
                ("name", models.CharField(max_length=100, verbose_name="展示名称")),
                ("provider", models.CharField(max_length=50, verbose_name="提供商")),
                ("icon", models.CharField(blank=True, default="", max_length=64, verbose_name="图标标识")),
                ("description", models.CharField(blank=True, default="", max_length=255, verbose_name="描述")),
                ("sort_order", models.IntegerField(default=0, verbose_name="排序")),
                ("is_visible", models.BooleanField(default=True, verbose_name="是否展出")),
                ("created_at", models.DateTimeField(default=django.utils.timezone.now, verbose_name="创建时间")),
                ("updated_at", models.DateTimeField(auto_now=True, verbose_name="更新时间")),
            ],
            options={
                "verbose_name": "模型目录",
                "verbose_name_plural": "模型目录",
                "ordering": ["sort_order", "model_id"],
            },
        ),
        migrations.AddIndex(
            model_name="modelcatalog",
            index=models.Index(fields=["is_visible", "sort_order"], name="mcat_vis_sort_idx"),
        ),
        migrations.AddIndex(
            model_name="modelcatalog",
            index=models.Index(fields=["provider"], name="mcat_provider_idx"),
        ),
        migrations.AddConstraint(
            model_name="modelcatalog",
            constraint=models.UniqueConstraint(fields=("model_id",), name="mcat_model_id_uniq"),
        ),
        migrations.RunPython(seed_model_catalog, unseed_model_catalog),
    ]

