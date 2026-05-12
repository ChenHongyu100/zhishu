# syntax=docker/dockerfile:1.7
# ============ 多阶段构建：Builder 阶段 ============
FROM python:3.11-slim AS builder

# 安装编译依赖（仅构建阶段需要）
ARG APT_MIRROR=mirrors.tuna.tsinghua.edu.cn
RUN set -eux; \
    . /etc/os-release; \
    CODENAME="${VERSION_CODENAME:-bookworm}"; \
    mkdir -p /etc/apt/apt.conf.d /etc/apt/sources.list.d; \
    printf '%s\n' \
      'Acquire::Retries "3";' \
      'Acquire::http::Timeout "30";' \
      'Acquire::https::Timeout "30";' \
      'Acquire::Languages "none";' \
      > /etc/apt/apt.conf.d/99codex-speed; \
    rm -f /etc/apt/sources.list; \
    printf '%s\n' \
      'Types: deb' \
      "URIs: https://${APT_MIRROR}/debian" \
      "Suites: ${CODENAME} ${CODENAME}-updates" \
      'Components: main contrib non-free non-free-firmware' \
      'Signed-By: /usr/share/keyrings/debian-archive-keyring.gpg' \
      '' \
      'Types: deb' \
      "URIs: https://${APT_MIRROR}/debian-security" \
      "Suites: ${CODENAME}-security" \
      'Components: main contrib non-free non-free-firmware' \
      'Signed-By: /usr/share/keyrings/debian-archive-keyring.gpg' \
      > /etc/apt/sources.list.d/debian.sources; \
    apt-get update; \
    apt-get install -y --no-install-recommends \
      build-essential \
      libpq-dev \
      curl; \
    rm -rf /var/lib/apt/lists/*

WORKDIR /build

# 先复制依赖文件，利用Docker层缓存
COPY requirements.txt .

# 安装Python包到临时目录（使用BuildKit缓存加速）
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install --user --no-warn-script-location \
    -r requirements.txt \
    -i https://mirrors.tuna.tsinghua.edu.cn/pypi/web/simple && \
    # 清理不必要的文件以减小镜像大小
    # 注意：保留 django/test 目录，rest_framework_simplejwt 依赖它
    find /root/.local -type d -name "tests" -not -path "*/django/test" -exec rm -rf {} + 2>/dev/null || true && \
    find /root/.local -type d -name "test" -not -path "*/django/test" -exec rm -rf {} + 2>/dev/null || true && \
    find /root/.local -name "*.pyc" -delete && \
    find /root/.local -name "*.pyo" -delete && \
    find /root/.local -name "__pycache__" -type d -exec rm -rf {} + 2>/dev/null || true && \
    # 删除 sentence-transformers 的预训练模型缓存（运行时按需下载）
    rm -rf /root/.cache/torch /root/.cache/huggingface 2>/dev/null || true

# ============ 最终运行时阶段 ============
FROM python:3.11-slim

# 只安装运行时必需的系统包（不包含编译工具）
ARG APT_MIRROR=mirrors.tuna.tsinghua.edu.cn
RUN set -eux; \
    . /etc/os-release; \
    CODENAME="${VERSION_CODENAME:-bookworm}"; \
    mkdir -p /etc/apt/sources.list.d; \
    rm -f /etc/apt/sources.list; \
    printf '%s\n' \
      'Types: deb' \
      "URIs: https://${APT_MIRROR}/debian" \
      "Suites: ${CODENAME} ${CODENAME}-updates" \
      'Components: main' \
      'Signed-By: /usr/share/keyrings/debian-archive-keyring.gpg' \
      > /etc/apt/sources.list.d/debian.sources; \
    apt-get update; \
    apt-get install -y --no-install-recommends \
      libpq5 \
      curl \
      ca-certificates; \
    rm -rf /var/lib/apt/lists/*; \
    apt-get clean

# 设置环境变量
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    DJANGO_SETTINGS_MODULE=config.settings \
    PATH=/root/.local/bin:$PATH \
    TRANSFORMERS_CACHE=/app/.cache/huggingface \
    SENTENCE_TRANSFORMERS_HOME=/app/.cache/sentence-transformers

WORKDIR /app

# 从builder阶段复制Python包（只复制必要的文件）
COPY --from=builder /root/.local /root/.local

# 复制应用代码（放在最后，代码变更不会重新安装依赖）
# 只复制必要的应用文件，排除数据目录
COPY --chown=root:root manage.py ./
COPY --chown=root:root config ./config
COPY --chown=root:root users ./users
COPY --chown=root:root document_processor ./document_processor
COPY --chown=root:root create_user.py init_users_secure.py ./

# 创建必要目录（使用 volume 挂载数据）
RUN mkdir -p /app/logs /app/media /app/staticfiles /app/.cache

# 健康检查
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/api/ || exit 1

EXPOSE 8000

# 生产环境使用 gunicorn
CMD ["sh", "-c", "python manage.py migrate && gunicorn config.wsgi:application --bind 0.0.0.0:8000 --workers ${GUNICORN_WORKERS:-2} --threads ${GUNICORN_THREADS:-4} --timeout ${GUNICORN_TIMEOUT:-300} --access-logfile - --error-logfile - --log-level ${GUNICORN_LOG_LEVEL:-info}"]
