import re

from django.conf import settings
from django.core.management.base import BaseCommand
from django.db import transaction

from document_processor.models import ModelConfig


def _mask_secret(value: str) -> str:
    if not value:
        return ""
    if len(value) <= 8:
        return "*" * len(value)
    return f"{value[:3]}***{value[-4:]}"


def _normalize_name(text: str) -> str:
    text = (text or "").strip()
    return re.sub(r"\s+", " ", text)


class Command(BaseCommand):
    help = "Upsert model configs from .env/settings into document_processor_modelconfig."

    def add_arguments(self, parser):
        parser.add_argument(
            "--activate-provider",
            default="",
            help="If set, mark the first matching provider config as active (and deactivate others).",
        )
        parser.add_argument(
            "--activate-if-none",
            action="store_true",
            help="If no active config exists, activate the first inserted/updated config.",
        )

    def handle(self, *args, **options):
        candidates = []

        if getattr(settings, "XFYUN_APPID", "") and getattr(settings, "XFYUN_API_KEY", "") and getattr(
            settings, "XFYUN_API_SECRET", ""
        ):
            candidates.append(
                dict(
                    provider="xfyun",
                    name=_normalize_name("讯飞星火"),
                    api_url="xfyun-websocket",
                    api_key=settings.XFYUN_API_KEY,
                    model_name="spark",
                    extra_headers={},
                    extra_params={
                        "appid": settings.XFYUN_APPID,
                        "api_secret": settings.XFYUN_API_SECRET,
                    },
                )
            )

        if getattr(settings, "SF_DEEPSEEK_API_URL", "") and getattr(settings, "SF_DEEPSEEK_API_KEY", "") and getattr(
            settings, "SF_MODEL_NAME", ""
        ):
            candidates.append(
                dict(
                    provider="zhipu",
                    name=_normalize_name(f"智谱AI ({settings.SF_MODEL_NAME})"),
                    api_url=settings.SF_DEEPSEEK_API_URL,
                    api_key=settings.SF_DEEPSEEK_API_KEY,
                    model_name=settings.SF_MODEL_NAME,
                    extra_headers={},
                )
            )

        if (
            getattr(settings, "SILICONFLOW_API_URL", "")
            and getattr(settings, "SILICONFLOW_API_KEY", "")
            and getattr(settings, "SILICONFLOW_MODEL_NAME", "")
        ):
            candidates.append(
                dict(
                    provider="siliconflow",
                    name=_normalize_name(f"SiliconFlow ({settings.SILICONFLOW_MODEL_NAME})"),
                    api_url=settings.SILICONFLOW_API_URL,
                    api_key=settings.SILICONFLOW_API_KEY,
                    model_name=settings.SILICONFLOW_MODEL_NAME,
                    extra_headers={},
                    extra_params={
                        "enable_thinking": False,
                        "thinking_budget": 4096,
                        "min_p": 0.05,
                        "top_k": 50,
                        "response_format": {"type": "text"},
                    },
                )
            )

        if (
            getattr(settings, "OPENROUTER_API_URL", "")
            and getattr(settings, "OPENROUTER_API_KEY", "")
            and getattr(settings, "OPENROUTER_MODEL_NAME", "")
        ):
            extra_headers = {}
            if getattr(settings, "OPENROUTER_SITE_URL", ""):
                extra_headers["HTTP-Referer"] = settings.OPENROUTER_SITE_URL
            if getattr(settings, "OPENROUTER_SITE_NAME", ""):
                extra_headers["X-Title"] = settings.OPENROUTER_SITE_NAME

            candidates.append(
                dict(
                    provider="openrouter",
                    name=_normalize_name(f"OpenRouter ({settings.OPENROUTER_MODEL_NAME})"),
                    api_url=settings.OPENROUTER_API_URL,
                    api_key=settings.OPENROUTER_API_KEY,
                    model_name=settings.OPENROUTER_MODEL_NAME,
                    extra_headers=extra_headers,
                )
            )

        if getattr(settings, "MOONSHOT_API_URL", "") and getattr(settings, "MOONSHOT_API_KEY", "") and getattr(
            settings, "MOONSHOT_MODEL_NAME", ""
        ):
            candidates.append(
                dict(
                    provider="moonshot",
                    name=_normalize_name(f"Moonshot ({settings.MOONSHOT_MODEL_NAME})"),
                    api_url=settings.MOONSHOT_API_URL,
                    api_key=settings.MOONSHOT_API_KEY,
                    model_name=settings.MOONSHOT_MODEL_NAME,
                    extra_headers={},
                )
            )

        if (
            getattr(settings, "DEEPSEEK_R1_API_URL", "")
            and getattr(settings, "DEEPSEEK_R1_API_KEY", "")
            and getattr(settings, "DEEPSEEK_R1_MODEL_NAME", "")
        ):
            candidates.append(
                dict(
                    provider="siliconflow",
                    name=_normalize_name(f"DeepSeek R1 ({settings.DEEPSEEK_R1_MODEL_NAME})"),
                    api_url=settings.DEEPSEEK_R1_API_URL,
                    api_key=settings.DEEPSEEK_R1_API_KEY,
                    model_name=settings.DEEPSEEK_R1_MODEL_NAME,
                    extra_headers={},
                    extra_params={
                        "enable_thinking": True,
                        "thinking_budget": 4096,
                        "min_p": 0.05,
                        "top_k": 50,
                        "response_format": {"type": "text"},
                    },
                )
            )

        if not candidates:
            self.stdout.write(self.style.WARNING("No model configs found in current settings/.env."))
            return

        activate_provider = (options.get("activate_provider") or "").strip().lower()
        activate_if_none = bool(options.get("activate_if_none"))

        with transaction.atomic():
            touched = []
            for item in candidates:
                obj, created = ModelConfig.objects.update_or_create(
                    provider=item["provider"],
                    model_name=item["model_name"],
                    defaults=dict(
                        name=item["name"],
                        api_url=item["api_url"],
                        api_key=item["api_key"],
                        extra_headers=item.get("extra_headers") or {},
                        extra_params=item.get("extra_params") or {},
                    ),
                )
                touched.append(obj)
                self.stdout.write(
                    f"{'CREATED' if created else 'UPDATED'} provider={obj.provider} model={obj.model_name} api_key={_mask_secret(obj.api_key)}"
                )

            if activate_provider:
                chosen = next((x for x in touched if x.provider == activate_provider), None)
                if not chosen:
                    self.stdout.write(
                        self.style.WARNING(f"--activate-provider={activate_provider} not found in synced configs.")
                    )
                else:
                    chosen.is_active = True
                    chosen.save(update_fields=["is_active", "updated_at"])
                    self.stdout.write(self.style.SUCCESS(f"ACTIVATED provider={chosen.provider} model={chosen.model_name}"))
            elif activate_if_none and not ModelConfig.objects.filter(is_active=True).exists():
                chosen = touched[0]
                chosen.is_active = True
                chosen.save(update_fields=["is_active", "updated_at"])
                self.stdout.write(self.style.SUCCESS(f"ACTIVATED provider={chosen.provider} model={chosen.model_name}"))
