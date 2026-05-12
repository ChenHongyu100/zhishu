import uuid

from django.conf import settings
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from users.models import User
from .models import ModelCatalog, UserModelAllocation, ModelConfig


SUPER_ADMIN_USERNAMES = getattr(settings, "SUPER_ADMIN_USERNAMES", ["caihd", "admin"])


def _ensure_super_admin(request):
    user = request.user
    if not user.is_authenticated:
        return Response({"detail": "Authentication required"}, status=status.HTTP_401_UNAUTHORIZED)
    # 使用 is_superuser 属性判断超级管理员权限
    if not user.is_superuser:
        return Response({"detail": "Forbidden: Superuser required"}, status=status.HTTP_403_FORBIDDEN)
    return None


def _is_protected_superadmin(username):
    """检查是否为受保护的超级管理员（不可被修改权限）"""
    return username in SUPER_ADMIN_USERNAMES


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def admin_user_list(request):
    denied = _ensure_super_admin(request)
    if denied:
        return denied

    users = User.objects.all().order_by("username")
    return Response(
        [
            {
                "user_id": str(u.user_id),
                "username": u.username,
                "is_active": u.is_active,
                "is_staff": u.is_staff,
                "is_superuser": u.is_superuser,
                "date_joined": u.date_joined,
                "last_login": u.last_login,
            }
            for u in users
        ]
    )


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def grant_admin_role(request):
    denied = _ensure_super_admin(request)
    if denied:
        return denied

    raw_user_id = request.data.get("user_id")
    if not raw_user_id:
        return Response({"error": "缺少 user_id"}, status=status.HTTP_400_BAD_REQUEST)

    try:
        user_uuid = uuid.UUID(str(raw_user_id))
    except (ValueError, TypeError):
        return Response({"error": "user_id 格式不正确"}, status=status.HTTP_400_BAD_REQUEST)

    try:
        target = User.objects.get(user_id=user_uuid)
    except User.DoesNotExist:
        return Response({"error": "用户不存在"}, status=status.HTTP_404_NOT_FOUND)

    if target.is_superuser or _is_protected_superadmin(target.username):
        return Response({"error": "不允许修改超级管理员"}, status=status.HTTP_400_BAD_REQUEST)

    if not target.is_staff:
        target.is_staff = True
        target.save(update_fields=["is_staff"])

    return Response(
        {
            "user_id": str(target.user_id),
            "username": target.username,
            "is_staff": target.is_staff,
        }
    )


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def set_user_roles(request):
    denied = _ensure_super_admin(request)
    if denied:
        return denied

    raw_user_id = request.data.get("user_id")
    if not raw_user_id:
        return Response({"error": "缺少 user_id"}, status=status.HTTP_400_BAD_REQUEST)

    try:
        user_uuid = uuid.UUID(str(raw_user_id))
    except (ValueError, TypeError):
        return Response({"error": "user_id 格式不正确"}, status=status.HTTP_400_BAD_REQUEST)

    try:
        target = User.objects.get(user_id=user_uuid)
    except User.DoesNotExist:
        return Response({"error": "用户不存在"}, status=status.HTTP_404_NOT_FOUND)

    if _is_protected_superadmin(target.username):
        return Response({"error": "不允许修改超级管理员"}, status=status.HTTP_400_BAD_REQUEST)

    has_staff = "is_staff" in request.data
    has_superuser = "is_superuser" in request.data
    if not has_staff and not has_superuser:
        return Response({"error": "缺少 is_staff 或 is_superuser"}, status=status.HTTP_400_BAD_REQUEST)

    if has_staff and not isinstance(request.data.get("is_staff"), bool):
        return Response({"error": "is_staff 必须为布尔值"}, status=status.HTTP_400_BAD_REQUEST)
    if has_superuser and not isinstance(request.data.get("is_superuser"), bool):
        return Response({"error": "is_superuser 必须为布尔值"}, status=status.HTTP_400_BAD_REQUEST)

    if has_staff:
        target.is_staff = request.data["is_staff"]

    if has_superuser:
        target.is_superuser = request.data["is_superuser"]
        if target.is_superuser:
            target.is_staff = True

    if target.is_superuser and not target.is_staff:
        return Response({"error": "超级管理员必须为管理员(is_staff=true)"}, status=status.HTTP_400_BAD_REQUEST)

    update_fields = []
    if has_staff or (has_superuser and target.is_superuser):
        update_fields.append("is_staff")
    if has_superuser:
        update_fields.append("is_superuser")

    if update_fields:
        target.save(update_fields=update_fields)

    return Response(
        {
            "user_id": str(target.user_id),
            "username": target.username,
            "is_staff": target.is_staff,
            "is_superuser": target.is_superuser,
        }
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def model_catalog_list(request):
    """返回对所有登录用户可见的模型列表（仅包含展出的模型）。

    普通用户只能看到已分配的模型，超级管理员可以看到所有可见模型。
    """
    user = request.user

    # 超级管理员可以看到所有可见模型
    if user.is_superuser:
        models = ModelCatalog.objects.filter(is_visible=True)
    else:
        # 普通用户只能看到已分配的模型
        allocated_model_ids = UserModelAllocation.objects.filter(
            user=user
        ).values_list('model_id', flat=True)

        # 只返回已分配且可见的模型
        models = ModelCatalog.objects.filter(
            model_id__in=allocated_model_ids,
            is_visible=True
        )

    return Response(
        [
            {
                "id": m.model_id,
                "name": m.name,
                "provider": m.provider,
                "icon": m.icon,
                "description": m.description,
                "sort_order": m.sort_order,
            }
            for m in models.order_by("sort_order", "model_id")
        ]
    )


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def admin_model_catalog_list(request):
    denied = _ensure_super_admin(request)
    if denied:
        return denied

    models = ModelCatalog.objects.all().order_by("sort_order", "model_id")
    return Response(
        [
            {
                "id": m.model_id,
                "name": m.name,
                "provider": m.provider,
                "icon": m.icon,
                "description": m.description,
                "sort_order": m.sort_order,
                "is_visible": m.is_visible,
            }
            for m in models
        ]
    )


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def admin_set_model_visibility(request):
    denied = _ensure_super_admin(request)
    if denied:
        return denied

    model_id = (request.data.get("model_id") or request.data.get("id") or "").strip()
    if not model_id:
        return Response({"error": "缺少 model_id"}, status=status.HTTP_400_BAD_REQUEST)

    if "is_visible" not in request.data or not isinstance(request.data.get("is_visible"), bool):
        return Response({"error": "is_visible 必须为布尔值"}, status=status.HTTP_400_BAD_REQUEST)

    try:
        model = ModelCatalog.objects.get(model_id=model_id)
    except ModelCatalog.DoesNotExist:
        return Response({"error": "模型不存在"}, status=status.HTTP_404_NOT_FOUND)

    model.is_visible = request.data["is_visible"]
    model.save(update_fields=["is_visible"])

    return Response(
        {
            "id": model.model_id,
            "is_visible": model.is_visible,
        }
    )


# ==================== 用户模型分配管理 API ====================

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def admin_user_model_allocations(request):
    """获取指定用户的模型分配列表（超级管理员专用）

    注意：超级管理员只能分配给自己拥有的模型权限
    """
    denied = _ensure_super_admin(request)
    if denied:
        return denied

    user_id = request.query_params.get("user_id")
    if not user_id:
        return Response({"error": "缺少 user_id 参数"}, status=status.HTTP_400_BAD_REQUEST)

    try:
        user_uuid = uuid.UUID(str(user_id))
        user = User.objects.get(user_id=user_uuid)
    except (ValueError, User.DoesNotExist):
        return Response({"error": "用户不存在"}, status=status.HTTP_404_NOT_FOUND)

    # 获取所有模型（用于显示），不再限制只显示可见模型
    # 超级管理员应该能看到所有模型来分配给用户
    all_models = ModelCatalog.objects.all().order_by("sort_order", "model_id")

    # 获取目标用户已分配的模型
    allocations = UserModelAllocation.objects.filter(user=user).select_related('assigned_by')
    allocated_model_ids = set(allocations.values_list('model_id', flat=True))

    return Response({
        "user_id": str(user.user_id),
        "username": user.username,
        "allocated_models": [
            {
                "model_id": a.model_id,
                "assigned_at": a.assigned_at,
                "assigned_by": {
                    "user_id": str(a.assigned_by.user_id),
                    "username": a.assigned_by.username
                } if a.assigned_by else None
            }
            for a in allocations
        ],
        "available_models": [
            {
                "id": m.model_id,
                "name": m.name,
                "provider": m.provider,
                "icon": m.icon,
                "is_visible": m.is_visible,
                "allocated": m.model_id in allocated_model_ids
            }
            for m in all_models
        ]
    })


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def admin_assign_model_to_user(request):
    """给指定用户分配模型（超级管理员专用）

    注意：只能分配管理员自己拥有的模型权限
    """
    denied = _ensure_super_admin(request)
    if denied:
        return denied

    user_id = request.data.get("user_id")
    model_id = request.data.get("model_id")

    if not user_id or not model_id:
        return Response({"error": "缺少 user_id 或 model_id"}, status=status.HTTP_400_BAD_REQUEST)

    try:
        user_uuid = uuid.UUID(str(user_id))
        user = User.objects.get(user_id=user_uuid)
    except (ValueError, User.DoesNotExist):
        return Response({"error": "用户不存在"}, status=status.HTTP_404_NOT_FOUND)

    # 验证模型是否存在
    try:
        model = ModelCatalog.objects.get(model_id=str(model_id).strip())
    except ModelCatalog.DoesNotExist:
        return Response({"error": "模型不存在"}, status=status.HTTP_404_NOT_FOUND)

    # 检查管理员是否有权分配此模型
    admin_model_ids = set(ModelCatalog.objects.filter(
        is_visible=True
    ).values_list('model_id', flat=True))

    if model.model_id not in admin_model_ids:
        return Response({"error": "无权分配此模型（超出您的权限范围）"}, status=status.HTTP_403_FORBIDDEN)

    # 创建分配记录（使用 get_or_create 防止重复）
    allocation, created = UserModelAllocation.objects.get_or_create(
        user=user,
        model_id=model.model_id,
        defaults={'assigned_by': request.user}
    )

    if not created:
        return Response({"message": "该模型已分配给此用户"}, status=status.HTTP_200_OK)

    return Response({
        "message": "模型分配成功",
        "user_id": str(user.user_id),
        "username": user.username,
        "model_id": model.model_id,
        "model_name": model.name,
        "assigned_at": allocation.assigned_at
    }, status=status.HTTP_201_CREATED)


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def admin_revoke_model_from_user(request):
    """移除指定用户的模型分配（超级管理员专用）"""
    denied = _ensure_super_admin(request)
    if denied:
        return denied

    user_id = request.data.get("user_id")
    model_id = request.data.get("model_id")

    if not user_id or not model_id:
        return Response({"error": "缺少 user_id 或 model_id"}, status=status.HTTP_400_BAD_REQUEST)

    try:
        user_uuid = uuid.UUID(str(user_id))
        user = User.objects.get(user_id=user_uuid)
    except (ValueError, User.DoesNotExist):
        return Response({"error": "用户不存在"}, status=status.HTTP_404_NOT_FOUND)

    # 删除分配记录
    deleted_count, _ = UserModelAllocation.objects.filter(
        user=user,
        model_id=str(model_id).strip()
    ).delete()

    if deleted_count == 0:
        return Response({"error": "该用户未被分配此模型"}, status=status.HTTP_404_NOT_FOUND)

    return Response({
        "message": "模型分配已移除",
        "user_id": str(user.user_id),
        "username": user.username,
        "model_id": model_id
    })


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def admin_set_user_models(request):
    """批量设置用户的模型分配（替换整个列表）

    注意：超级管理员只能分配给自己拥有的模型权限
    """
    denied = _ensure_super_admin(request)
    if denied:
        return denied

    user_id = request.data.get("user_id")
    model_ids = request.data.get("model_ids", [])  # 列表

    if not user_id:
        return Response({"error": "缺少 user_id"}, status=status.HTTP_400_BAD_REQUEST)

    if not isinstance(model_ids, list):
        return Response({"error": "model_ids 必须是列表"}, status=status.HTTP_400_BAD_REQUEST)

    try:
        user_uuid = uuid.UUID(str(user_id))
        user = User.objects.get(user_id=user_uuid)
    except (ValueError, User.DoesNotExist):
        return Response({"error": "用户不存在"}, status=status.HTTP_404_NOT_FOUND)

    # 获取当前超级管理员拥有的模型（只能分配自己已有的模型）
    admin_model_ids = set(ModelCatalog.objects.filter(
        is_visible=True
    ).values_list('model_id', flat=True))

    # 验证所有模型是否存在且在管理员权限范围内
    valid_models = ModelCatalog.objects.filter(model_id__in=model_ids)
    valid_model_ids = set(valid_models.values_list('model_id', flat=True))

    # 检查是否有超出管理员权限的模型
    invalid_ids = set(model_ids) - valid_model_ids
    if invalid_ids:
        return Response({"error": f"以下模型不存在: {', '.join(invalid_ids)}"}, status=status.HTTP_400_BAD_REQUEST)

    unauthorized_ids = set(model_ids) - admin_model_ids
    if unauthorized_ids:
        return Response({"error": f"无权分配以下模型（超出您的权限范围）: {', '.join(unauthorized_ids)}"}, status=status.HTTP_403_FORBIDDEN)

    # 删除旧分配，创建新分配
    UserModelAllocation.objects.filter(user=user).delete()

    allocations = [
        UserModelAllocation(user=user, model_id=mid, assigned_by=request.user)
        for mid in model_ids
    ]
    UserModelAllocation.objects.bulk_create(allocations)

    return Response({
        "message": "用户模型分配已更新",
        "user_id": str(user.user_id),
        "username": user.username,
        "model_count": len(model_ids),
        "models": [
            {"model_id": m.model_id, "name": m.name}
            for m in valid_models
        ]
    })


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def user_available_models(request):
    """获取当前用户可用的模型列表

    返回：
    1. ModelCatalog 中可见且已分配的模型（普通用户）或所有可见模型（超级管理员）
    
    注意：不再返回 ModelConfig，因为 ModelConfig 的启用/停用会自动同步到 ModelCatalog 的 is_visible
    """
    user = request.user
    result = []

    # 获取 ModelCatalog 中的可见模型
    # 超级管理员可以看到所有可见模型
    if user.is_superuser:
        catalog_models = ModelCatalog.objects.filter(is_visible=True)
    else:
        # 普通用户只能看到已分配的模型
        allocated_model_ids = UserModelAllocation.objects.filter(
            user=user
        ).values_list('model_id', flat=True)

        # 只返回已分配且可见的模型
        catalog_models = ModelCatalog.objects.filter(
            model_id__in=allocated_model_ids,
            is_visible=True
        )

    # 添加模型到结果中
    for m in catalog_models.order_by("sort_order", "model_id"):
        result.append({
            "id": m.model_id,
            "name": m.name,
            "provider": m.provider,
            "icon": m.icon,
            "description": m.description,
            "sort_order": m.sort_order
        })

    return Response(result)


# ==================== 用户用量统计和知识库管理 API ====================

@api_view(["GET"])
@permission_classes([IsAuthenticated])
def admin_user_token_usage(request):
    """获取指定用户的 Token 使用统计（超级管理员专用）"""
    from django.db.models import Sum, Count
    from django.utils import timezone
    from datetime import timedelta, date
    from document_processor.models import TokenUsage

    denied = _ensure_super_admin(request)
    if denied:
        return denied

    user_id = request.query_params.get("user_id")
    days = request.query_params.get("days", 30)

    if not user_id:
        return Response({"error": "缺少 user_id 参数"}, status=status.HTTP_400_BAD_REQUEST)

    try:
        user_uuid = uuid.UUID(str(user_id))
        user = User.objects.get(user_id=user_uuid)
    except (ValueError, User.DoesNotExist):
        return Response({"error": "用户不存在"}, status=status.HTTP_404_NOT_FOUND)

    try:
        days_int = int(days)
        if days_int not in [7, 30, 90]:
            days_int = 30
    except (ValueError, TypeError):
        days_int = 30

    # 计算日期范围
    end_date = timezone.now().date()
    start_date = end_date - timedelta(days=days_int)

    # 获取指定时间范围内的使用记录
    usage_records = TokenUsage.objects.filter(
        user=user,
        date__gte=start_date,
        date__lte=end_date
    ).order_by('-date', '-created_at')

    # 汇总统计
    summary = usage_records.aggregate(
        total_tokens=Sum('total_tokens'),
        total_input_tokens=Sum('input_tokens'),
        total_output_tokens=Sum('output_tokens'),
        total_requests=Count('id')
    )

    # 今日统计
    today = timezone.now().date()
    today_records = usage_records.filter(date=today)
    today_summary = today_records.aggregate(
        total_tokens=Sum('total_tokens'),
        total_requests=Count('id')
    )

    # 本月统计
    month_start = date(today.year, today.month, 1)
    this_month_records = usage_records.filter(date__gte=month_start)
    this_month_summary = this_month_records.aggregate(
        total_tokens=Sum('total_tokens'),
        total_requests=Count('id')
    )

    # 按模型统计
    by_model = list(usage_records.values(
        'model_id', 'model_name'
    ).annotate(
        total_tokens=Sum('total_tokens'),
        total_input_tokens=Sum('input_tokens'),
        total_output_tokens=Sum('output_tokens'),
        total_requests=Count('id')
    ).order_by('-total_tokens'))

    # 按日期统计
    by_date = []
    current_date = start_date
    while current_date <= end_date:
        date_records = usage_records.filter(date=current_date)
        date_summary = date_records.aggregate(
            total_tokens=Sum('total_tokens'),
            total_requests=Count('id')
        )
        by_date.append({
            'date': current_date.isoformat(),
            'total_tokens': date_summary['total_tokens'] or 0,
            'total_requests': date_summary['total_requests'] or 0
        })
        current_date += timedelta(days=1)

    return Response({
        'user_id': str(user.user_id),
        'username': user.username,
        'summary': {
            'total_tokens': summary['total_tokens'] or 0,
            'total_input_tokens': summary['total_input_tokens'] or 0,
            'total_output_tokens': summary['total_output_tokens'] or 0,
        },
        'today': {
            'total_tokens': today_summary['total_tokens'] or 0,
            'total_requests': today_summary['total_requests'] or 0,
        },
        'this_month': {
            'total_tokens': this_month_summary['total_tokens'] or 0,
            'total_requests': this_month_summary['total_requests'] or 0,
        },
        'by_model': by_model,
        'by_date': by_date,
    })


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def admin_user_knowledge_bases(request):
    """获取知识库列表（超级管理员专用）"""
    from document_processor.models import KnowledgeBase, Document

    denied = _ensure_super_admin(request)
    if denied:
        return denied

    # 获取所有知识库
    knowledge_bases = KnowledgeBase.objects.all().order_by('-created_at')

    # 获取每个知识库的文档数量
    kb_list = []
    for kb in knowledge_bases:
        doc_count = Document.objects.filter(knowledge_base=kb).count()
        kb_list.append({
            'id': kb.id,
            'name': kb.name,
            'description': kb.description,
            'created_at': kb.created_at.isoformat(),
            'updated_at': kb.updated_at.isoformat(),
            'document_count': doc_count
        })

    return Response({
        'knowledge_bases': kb_list,
        'total_count': len(kb_list)
    })
