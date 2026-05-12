import os
import sys
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent.parent

# 从项目根目录加载 .env 文件（先加载再读取 DB_ENGINE）
env_path = BASE_DIR / '.env'
load_dotenv(dotenv_path=env_path)

# 需要在加载 .env 之后判断数据库引擎，否则会忽略 .env 中的 DB_ENGINE=mysql 设置
if os.getenv('DB_ENGINE', 'sqlite').lower().strip() == 'mysql':
    try:
        import pymysql
        pymysql.install_as_MySQLdb()
    except Exception:
        pass

SECRET_KEY = os.getenv('DJANGO_SECRET_KEY', 'django-insecure-change-this-in-production')

DEBUG = os.getenv('DEBUG', 'True') == 'True'

# 超级管理员用户名（项目约定）
SUPER_ADMIN_USERNAME = os.getenv('SUPER_ADMIN_USERNAME', 'caihd').strip()

# 安全优化：生产环境不允许使用通配符
ALLOWED_HOSTS_STR = os.getenv('ALLOWED_HOSTS', '123.56.88.190,127.0.0.1,localhost')
ALLOWED_HOSTS = ALLOWED_HOSTS_STR.split(',') if ALLOWED_HOSTS_STR != '*' else ['*'] if DEBUG else []

INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    'rest_framework',
    'rest_framework_simplejwt',
    'corsheaders',
    'users.apps.UsersConfig',
    'document_processor',
]

MIDDLEWARE = [
    'django.middleware.security.SecurityMiddleware',
    'corsheaders.middleware.CorsMiddleware',
    'django.contrib.sessions.middleware.SessionMiddleware',
    'django.middleware.common.CommonMiddleware',
    # 注意：对于纯 REST API（使用 JWT 认证），不需要 CSRF 保护
    # 如果需要同时支持传统表单和 API，可以保留此中间件并在 API 视图上使用 @csrf_exempt
    # 'django.middleware.csrf.CsrfViewMiddleware',
    'django.contrib.auth.middleware.AuthenticationMiddleware',
    'django.contrib.messages.middleware.MessageMiddleware',
    'django.middleware.clickjacking.XFrameOptionsMiddleware',
]

# CSRF settings for API
CSRF_TRUSTED_ORIGINS = ['http://localhost:3000', 'http://localhost:5173']

ROOT_URLCONF = 'config.urls'

TEMPLATES = [
    {
        'BACKEND': 'django.template.backends.django.DjangoTemplates',
        'DIRS': [],
        'APP_DIRS': True,
        'OPTIONS': {
            'context_processors': [
                'django.template.context_processors.debug',
                'django.template.context_processors.request',
                'django.contrib.auth.context_processors.auth',
                'django.contrib.messages.context_processors.messages',
            ],
        },
    },
]

WSGI_APPLICATION = 'config.wsgi.application'

DB_ENGINE = os.getenv('DB_ENGINE', 'sqlite').lower().strip()

# 测试环境默认使用 SQLite，避免依赖外部 MySQL（例如 CI / 沙箱无网络时）
if any(arg == 'test' for arg in sys.argv):
    DB_ENGINE = 'sqlite'

if DB_ENGINE == 'mysql':
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.mysql',
            'NAME': os.getenv('DB_NAME', 'public_inquiry'),
            'USER': os.getenv('DB_USER', ''),
            'PASSWORD': os.getenv('DB_PASSWORD', ''),
            'HOST': os.getenv('DB_HOST', '127.0.0.1'),
            'PORT': os.getenv('DB_PORT', '3306'),
            'OPTIONS': {
                'charset': 'utf8mb4',
                # 避免线上数据库不可达时接口长时间挂起（表现为前端“登录一直加载”）
                'connect_timeout': int(os.getenv('DB_CONNECT_TIMEOUT', '10')),
            },
            'CONN_MAX_AGE': int(os.getenv('DB_CONN_MAX_AGE', '60')),
        }
    }
else:
    DATABASES = {
        'default': {
            'ENGINE': 'django.db.backends.sqlite3',
            'NAME': BASE_DIR / 'db.sqlite3',
        }
    }

AUTH_PASSWORD_VALIDATORS = [
    {'NAME': 'django.contrib.auth.password_validation.UserAttributeSimilarityValidator'},
    {'NAME': 'django.contrib.auth.password_validation.MinimumLengthValidator'},
    {'NAME': 'django.contrib.auth.password_validation.CommonPasswordValidator'},
    {'NAME': 'django.contrib.auth.password_validation.NumericPasswordValidator'},
]

LANGUAGE_CODE = 'zh-hans'
TIME_ZONE = 'Asia/Shanghai'
USE_I18N = True
USE_TZ = True

STATIC_URL = 'static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

MEDIA_URL = 'media/'
MEDIA_ROOT = BASE_DIR / 'media'

DEFAULT_AUTO_FIELD = 'django.db.models.BigAutoField'

AUTH_USER_MODEL = 'users.User'

# CORS settings - 安全优化
CORS_ALLOW_ALL_ORIGINS = DEBUG  # 仅开发模式允许所有源
if not DEBUG:
    CORS_ALLOWED_ORIGINS = os.getenv('CORS_ALLOWED_ORIGINS', 'http://localhost:3000,http://localhost:5173').split(',')
else:
    CORS_ALLOWED_ORIGINS = os.getenv('CORS_ALLOWED_ORIGINS', 'http://localhost:3000,http://localhost:5173').split(',')
CORS_ALLOW_CREDENTIALS = True

# REST Framework settings
REST_FRAMEWORK = {
    'DEFAULT_PARSER_CLASSES': [
        'rest_framework.parsers.JSONParser',
        'rest_framework.parsers.MultiPartParser',
        'rest_framework.parsers.FormParser',
    ],
    'DEFAULT_RENDERER_CLASSES': [
        'rest_framework.renderers.JSONRenderer',
    ],
    'DEFAULT_PERMISSION_CLASSES': [
        'rest_framework.permissions.AllowAny',
    ],
    'DEFAULT_AUTHENTICATION_CLASSES': [
        'rest_framework_simplejwt.authentication.JWTAuthentication',
    ],
}

# JWT 配置
from datetime import timedelta

SIMPLE_JWT = {
    'ACCESS_TOKEN_LIFETIME': timedelta(hours=1),
    'REFRESH_TOKEN_LIFETIME': timedelta(days=7),
    'ROTATE_REFRESH_TOKENS': True,
    'BLACKLIST_AFTER_ROTATION': False,
    'UPDATE_LAST_LOGIN': True,
    'ALGORITHM': 'HS256',
    'SIGNING_KEY': SECRET_KEY,
    'AUTH_HEADER_TYPES': ('Bearer',),
    'AUTH_HEADER_NAME': 'HTTP_AUTHORIZATION',
    'USER_ID_FIELD': 'id',
    'USER_ID_CLAIM': 'user_id',
}

# 大语言模型 API 配置
SF_DEEPSEEK_API_URL = os.getenv('SF_DEEPSEEK_API_URL', 'https://open.bigmodel.cn/api/paas/v4')
SF_DEEPSEEK_API_KEY = os.getenv('SF_DEEPSEEK_API_KEY', '')
SF_MODEL_NAME = os.getenv('SF_MODEL_NAME', 'glm-4')
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')
DEEPSEEK_API_KEY = os.getenv('DEEPSEEK_API_KEY', '')

# 讯飞星火配置
XFYUN_APPID = os.getenv('XFYUN_APPID', '')
XFYUN_API_SECRET = os.getenv('XFYUN_API_SECRET', '')
XFYUN_API_KEY = os.getenv('XFYUN_API_KEY', '')

# Moonshot AI 配置
MOONSHOT_API_URL = os.getenv('MOONSHOT_API_URL', 'https://api.moonshot.cn/v1/chat/completions')
MOONSHOT_API_KEY = os.getenv('MOONSHOT_API_KEY', '')
MOONSHOT_MODEL_NAME = os.getenv('MOONSHOT_MODEL_NAME', 'moonshot-v1-8k')

# OpenRouter 配置
OPENROUTER_API_URL = os.getenv('OPENROUTER_API_URL', 'https://openrouter.ai/api/v1')
OPENROUTER_API_KEY = os.getenv('OPENROUTER_API_KEY', '')
OPENROUTER_MODEL_NAME = os.getenv('OPENROUTER_MODEL_NAME', 'openai/gpt-4o')
OPENROUTER_SITE_URL = os.getenv('OPENROUTER_SITE_URL', '')
OPENROUTER_SITE_NAME = os.getenv('OPENROUTER_SITE_NAME', '')

# SiliconFlow（OpenAI 兼容）配置
# 说明：base_url 形如 https://api.siliconflow.cn/v1
SILICONFLOW_API_URL = os.getenv('SILICONFLOW_API_URL', 'https://api.siliconflow.cn/v1')
SILICONFLOW_API_KEY = os.getenv('SILICONFLOW_API_KEY', '')
SILICONFLOW_MODEL_NAME = os.getenv('SILICONFLOW_MODEL_NAME', 'Pro/zai-org/GLM-4.7')

# DeepSeek 配置
DEEPSEEK_R1_API_URL = os.getenv('DEEPSEEK_R1_API_URL', 'https://api.siliconflow.cn/v1')
DEEPSEEK_R1_API_KEY = os.getenv('DEEPSEEK_R1_API_KEY', '')
DEEPSEEK_R1_MODEL_NAME = os.getenv('DEEPSEEK_R1_MODEL_NAME', 'deepseek-ai/DeepSeek-R1-0528-Qwen3-8B')



# 日志配置
LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'formatters': {
        'verbose': {
            'format': '{levelname} {asctime} {module} {message}',
            'style': '{',
        },
    },
    'handlers': {
        'file': {
            'level': 'INFO',
            'class': 'logging.handlers.RotatingFileHandler',
            'filename': BASE_DIR / 'logs' / 'django.log',
            'maxBytes': 1024 * 1024 * 10,  # 10MB
            'backupCount': 5,
            'formatter': 'verbose',
        },
        'console': {
            'level': 'INFO',
            'class': 'logging.StreamHandler',
            'formatter': 'verbose',
        },
    },
    'loggers': {
        'django': {
            'handlers': ['console', 'file'],
            'level': 'INFO',
            'propagate': False,
        },
        'document_processor': {
            'handlers': ['console', 'file'],
            'level': 'INFO',
            'propagate': False,
        },
    },
}

# ==================== 文件上传配置 ====================
# 最大上传文件大小：50MB
DATA_UPLOAD_MAX_MEMORY_SIZE = 52428800  # 50MB
FILE_UPLOAD_MAX_MEMORY_SIZE = 52428800  # 50MB

# 文件上传处理器
FILE_UPLOAD_HANDLERS = [
    'django.core.files.uploadhandler.MemoryFileUploadHandler',
    'django.core.files.uploadhandler.TemporaryFileUploadHandler',
]
