from django.conf import settings
from django.db import transaction
from django.db.utils import OperationalError, ProgrammingError

from users.models import User


def ensure_super_admin():
    """
    确保项目约定的超级管理员用户在数据库中为超级管理员。

    只做“提升权限/纠正标记”，不会创建用户或改密码，避免引入默认密码风险。
    """
    username = getattr(settings, "SUPER_ADMIN_USERNAME", "caihd")
    if not username:
        return

    try:
        with transaction.atomic():
            user = User.objects.filter(username=username).first()
            if not user:
                return

            update_fields = []
            if not user.is_staff:
                user.is_staff = True
                update_fields.append("is_staff")
            if not user.is_superuser:
                user.is_superuser = True
                update_fields.append("is_superuser")

            if update_fields:
                user.save(update_fields=update_fields)
    except (OperationalError, ProgrammingError):
        # 例如：迁移尚未完成/表不存在时，忽略即可
        return

