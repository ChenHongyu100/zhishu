import logging
import re
from django.contrib.auth import get_user_model
from django.utils import timezone

from .models import ChatRecord, DeepThinkRecord, KnowledgeBase, TokenUsage

logger = logging.getLogger(__name__)


def _extract_think_content(answer: str) -> str:
    """抓取 <think>...</think> 内容"""
    if not answer:
        return ""
    match = re.search(r"<think>(.*?)</think>", answer, flags=re.IGNORECASE | re.DOTALL)
    return match.group(1).strip() if match else ""


def log_inquiry(
    *,
    user=None,
    user_id=None,
    nickname: str = "",
    region: str = "",
    question: str,
    answer: str,
    model: str = "",
    model_id=None,
    model_display_name=None,
    knowledge_base_ids=None,
    has_file: bool = False,
    deep_think: bool = False,
    is_public: bool = True,
    input_tokens: int = 0,
    output_tokens: int = 0,
):
    now = timezone.now()
    nickname = (nickname or "").strip()
    nickname_for_lookup = "" if nickname == "匿名" else nickname
    user_obj = None
    try:
        if getattr(user, "is_authenticated", False):
            user_obj = user
        else:
            User = get_user_model()
            if user_id:
                # 尝试通过user_id（UUID）查询
                user_obj = User.objects.filter(user_id=user_id).first()
                if not user_obj:
                    # 检查user_id是否可以转换为整数，尝试通过id查询
                    try:
                        user_id_int = int(user_id)
                        user_obj = User.objects.filter(id=user_id_int).first()
                    except (TypeError, ValueError):
                        pass
            if not user_obj and nickname_for_lookup:
                user_obj = User.objects.filter(username=nickname_for_lookup).first()
    except Exception:
        logger.exception("Failed to resolve user for inquiry logging")

    resolved_username = nickname_for_lookup or getattr(user_obj, "username", "") or ""

    try:
        # 记录完整的问答日志
        effective_model_id = (model_id or model or "unknown")
        effective_model_id = str(effective_model_id).strip() or "unknown"
        effective_model_display_name = (model_display_name or "").strip() or _get_model_display_name(effective_model_id)

        chat_record = ChatRecord.objects.create(
            user=user_obj,
            username=resolved_username,
            region=(region or "").strip(),
            question=question,
            answer=answer or "",
            model_name=effective_model_id,
            has_file=bool(has_file),
            is_public=bool(is_public),
            created_at=now,
        )

        # 如果user_obj为None，但提供了user_id，直接设置user_id字段
        if not user_obj and user_id:
            chat_record.user_id = user_id
            chat_record.save()

        if knowledge_base_ids:
            if isinstance(knowledge_base_ids, (str, bytes)):
                ids = [x.strip() for x in str(knowledge_base_ids).split(",") if x.strip()]
            else:
                ids = list(knowledge_base_ids)
            try:
                ids = [int(x) for x in ids]
            except (TypeError, ValueError):
                ids = []
            if ids:
                valid_ids = list(
                    KnowledgeBase.objects.filter(id__in=ids).values_list("id", flat=True)
                )
                if valid_ids:
                    chat_record.knowledge_bases.set(valid_ids)

        # 如果开启深度思考，将思考内容单独存表
        if deep_think:
            think_content = _extract_think_content(answer or "")
            if think_content:
                deep_think_record = DeepThinkRecord.objects.create(
                    user=user_obj,
                    chat_record=chat_record,
                    question=question,
                    think_content=think_content,
                    model_name=model or "",
                    created_at=now,
                )
                # 如果user_obj为None，但提供了user_id，直接设置user_id字段
                if not user_obj and user_id:
                    deep_think_record.user_id = user_id
                    deep_think_record.save()

        # 记录 Token 使用量（如果有且用户存在）
        if user_obj and (input_tokens > 0 or output_tokens > 0):
            try:
                total_tokens = input_tokens + output_tokens
                TokenUsage.objects.create(
                    user=user_obj,
                    model_id=effective_model_id,
                    model_name=effective_model_display_name,
                    input_tokens=input_tokens,
                    output_tokens=output_tokens,
                    total_tokens=total_tokens,
                    created_at=now,
                )
                logger.info(
                    f"记录Token使用: 用户={resolved_username}, 模型={effective_model_id} ({effective_model_display_name}), tokens={total_tokens}"
                )
            except Exception:
                logger.exception("Failed to log token usage")

    except Exception:
        logger.exception("Failed to log inquiry/chat record")
        return


def _get_model_display_name(model_id: str) -> str:
    """获取模型的显示名称"""
    model_names = {
        'zhipu': '智谱AI',
        'xfyun': '讯飞星火',
        'moonshot': 'Moonshot',
        'deepseek': 'DeepSeek',
        'openai': 'OpenAI',
        'openrouter': 'OpenRouter',
        'siliconflow': 'SiliconFlow',
        'custom': '自定义',
        'glm-4': 'GLM-4',
        'glm-4-flash': 'GLM-4-Flash',
        'glm-4-plus': 'GLM-4-Plus',
        'gpt-4': 'GPT-4',
        'gpt-4o': 'GPT-4o',
        'gpt-4o-mini': 'GPT-4o-Mini',
        'gpt-3.5-turbo': 'GPT-3.5-Turbo',
        'deepseek-chat': 'DeepSeek-Chat',
        'deepseek-coder': 'DeepSeek-Coder',
        'moonshot-v1-8k': 'Moonshot-v1-8K',
        'moonshot-v1-32k': 'Moonshot-v1-32K',
        'moonshot-v1-128k': 'Moonshot-v1-128K',
    }
    return model_names.get(model_id, model_id)
