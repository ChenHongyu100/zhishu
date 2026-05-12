from django.contrib import admin
from .models import KnowledgeBase, Document, ModelConfig, ChatRecord, DeepThinkRecord


@admin.register(ModelConfig)
class ModelConfigAdmin(admin.ModelAdmin):
    """模型配置管理"""
    list_display = ['name', 'provider', 'model_name', 'is_active', 'created_at', 'updated_at']
    list_filter = ['provider', 'is_active']
    search_fields = ['name', 'model_name']
    readonly_fields = ['created_at', 'updated_at']
    
    fieldsets = (
        ('基本信息', {
            'fields': ('name', 'provider', 'is_active')
        }),
        ('API配置', {
            'fields': ('api_url', 'api_key', 'model_name')
        }),
        ('参数配置', {
            'fields': ('max_tokens', 'temperature', 'top_p', 'presence_penalty', 'frequency_penalty')
        }),
        ('高级配置', {
            'fields': ('extra_headers', 'extra_params')
        }),
        ('其他', {
            'fields': ('created_at', 'updated_at')
        }),
    )


@admin.register(KnowledgeBase)
class KnowledgeBaseAdmin(admin.ModelAdmin):
    """知识库管理"""
    list_display = ['name', 'created_at', 'updated_at']
    search_fields = ['name', 'description']
    readonly_fields = ['created_at', 'updated_at']


@admin.register(Document)
class DocumentAdmin(admin.ModelAdmin):
    """文档管理"""
    list_display = ['name', 'knowledge_base', 'status', 'file_size', 'created_at']
    list_filter = ['status', 'knowledge_base']
    search_fields = ['name']
    readonly_fields = ['created_at', 'file_size']


@admin.register(ChatRecord)
class ChatRecordAdmin(admin.ModelAdmin):
    """模型对话记录管理"""
    list_display = ['id', 'user', 'username', 'region', 'model_name', 'has_file', 'is_public', 'created_at']
    list_filter = ['model_name', 'has_file', 'is_public', 'user']
    search_fields = ['question', 'answer', 'model_name', 'username', 'region', 'user__username']
    readonly_fields = ['created_at']


@admin.register(DeepThinkRecord)
class DeepThinkRecordAdmin(admin.ModelAdmin):
    """深度思考记录管理"""
    list_display = ['id', 'user', 'model_name', 'created_at', 'chat_record']
    list_filter = ['model_name']
    search_fields = ['question', 'think_content', 'model_name', 'user__username']
    readonly_fields = ['created_at']


