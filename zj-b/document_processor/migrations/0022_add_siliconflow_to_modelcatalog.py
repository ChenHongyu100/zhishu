from django.db import migrations


def seed_siliconflow_model(apps, schema_editor):
    ModelCatalog = apps.get_model("document_processor", "ModelCatalog")
    ModelCatalog.objects.update_or_create(
        model_id="siliconflow",
        defaults={
            "name": "硅基流动",
            "provider": "siliconflow",
            "icon": "siliconflow",
            "description": "硅基流动（OpenAI 兼容）代理/模型服务",
            "sort_order": 50,
            "is_visible": True,
        },
    )


def unseed_siliconflow_model(apps, schema_editor):
    ModelCatalog = apps.get_model("document_processor", "ModelCatalog")
    ModelCatalog.objects.filter(model_id="siliconflow").delete()


class Migration(migrations.Migration):
    dependencies = [
        ("document_processor", "0021_usermodelallocation"),
    ]

    operations = [
        migrations.RunPython(seed_siliconflow_model, unseed_siliconflow_model),
    ]

