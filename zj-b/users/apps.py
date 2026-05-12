from django.apps import AppConfig


class UsersConfig(AppConfig):
    default_auto_field = "django.db.models.BigAutoField"
    name = "users"

    def ready(self):
        from django.db.models.signals import post_migrate

        # 避免在应用初始化阶段访问数据库（runserver/import 阶段会触发警告）。
        # 超级管理员的创建/校验放到迁移完成后执行。
        post_migrate.connect(
            _ensure_super_admin_after_migrate,
            sender=self,
            dispatch_uid="users.ensure_super_admin_after_migrate",
        )


def _ensure_super_admin_after_migrate(**kwargs):
    from .super_admin import ensure_super_admin

    ensure_super_admin()
