from rest_framework import serializers
from .models import (
    KnowledgeBase, Document, ModelConfig, MeetingRecord, MeetingListItem, Agent,
    Workflow, Plugin, AgentTemplate
)


class ModelConfigSerializer(serializers.ModelSerializer):
    """模型配置序列化器"""
    class Meta:
        model = ModelConfig
        fields = [
            'id',
            'name',
            'provider',
            'api_url',
            'api_key',
            'model_name',
            'is_active',
            'max_tokens',
            'temperature',
            'top_p',
            'presence_penalty',
            'frequency_penalty',
            'extra_headers',
            'extra_params',
            'created_at',
            'updated_at',
        ]
        read_only_fields = ['created_at', 'updated_at']
        extra_kwargs = {
            'api_key': {'write_only': True}  # API密钥只写不读
        }


class KnowledgeBaseSerializer(serializers.ModelSerializer):
    """知识库序列化器"""
    document_count = serializers.IntegerField(read_only=True)
    document_total_size = serializers.IntegerField(read_only=True)
    
    class Meta:
        model = KnowledgeBase
        fields = ['id', 'name', 'description', 'created_at', 'updated_at', 'document_count', 'document_total_size']
        read_only_fields = ['created_at', 'updated_at']


class DocumentSerializer(serializers.ModelSerializer):
    """文档序列化器"""
    class Meta:
        model = Document
        fields = ['id', 'knowledge_base', 'name', 'file', 'file_size', 'status', 'created_at']
        read_only_fields = ['created_at', 'file_size']


class DocumentUploadSerializer(serializers.Serializer):
    """文档上传序列化器"""
    file = serializers.FileField()


class DocumentProcessResultSerializer(serializers.Serializer):
    """文档处理结果序列化器"""
    replaced_count = serializers.IntegerField()
    variables = serializers.ListField(child=serializers.CharField())
    table_replaced = serializers.IntegerField()
    output_file = serializers.CharField(required=False)


class AIAnalysisSerializer(serializers.Serializer):
    """AI分析请求序列化器"""
    file = serializers.FileField()


class AIAnalysisResultSerializer(serializers.Serializer):
    """AI分析结果序列化器"""
    analysis = serializers.CharField()


class ChatMessageSerializer(serializers.Serializer):
    """聊天消息序列化器"""
    message = serializers.CharField()
    hasFile = serializers.BooleanField(default=False)
    region = serializers.CharField(required=False, allow_blank=True, max_length=64)


class ChatResponseSerializer(serializers.Serializer):
    """聊天响应序列化器"""
    reply = serializers.CharField()


class MeetingRecordSerializer(serializers.ModelSerializer):
    """会议记录序列化器"""
    key_points = serializers.SerializerMethodField()
    tasks = serializers.SerializerMethodField()
    decisions = serializers.SerializerMethodField()
    participants = serializers.SerializerMethodField()
    topics = serializers.SerializerMethodField()
    keywords = serializers.SerializerMethodField()

    class Meta:
        model = MeetingRecord
        fields = [
            "id",
            "title",
            "date",
            "location",
            "file",
            "original_text",
            "summary",
            "status",
            "created_at",
            "updated_at",
            "key_points",
            "tasks",
            "decisions",
            "participants",
            "topics",
            "keywords",
        ]
        read_only_fields = ['created_at', 'updated_at']

    def _items(self, obj, category: str):
        return list(
            obj.items.filter(category=category)
            .order_by("position", "id")
            .values_list("text", flat=True)
        )

    def get_key_points(self, obj):
        return self._items(obj, MeetingListItem.Category.KEY_POINT)

    def get_tasks(self, obj):
        return self._items(obj, MeetingListItem.Category.TASK)

    def get_decisions(self, obj):
        return self._items(obj, MeetingListItem.Category.DECISION)

    def get_participants(self, obj):
        return self._items(obj, MeetingListItem.Category.PARTICIPANT)

    def get_topics(self, obj):
        return self._items(obj, MeetingListItem.Category.TOPIC)

    def get_keywords(self, obj):
        return self._items(obj, MeetingListItem.Category.KEYWORD)


class MeetingAnalysisSerializer(serializers.Serializer):
    """会议分析请求序列化器"""
    file = serializers.FileField(required=False)
    text = serializers.CharField(required=False)
    title = serializers.CharField(required=False)
    date = serializers.DateTimeField(required=False)
    location = serializers.CharField(required=False)


class AgentSerializer(serializers.ModelSerializer):
    """智能体序列化器"""
    class Meta:
        model = Agent
        fields = '__all__'
        read_only_fields = ['created_at']


class AgentExecuteSerializer(serializers.Serializer):
    """智能体执行请求序列化器"""
    agent_id = serializers.IntegerField()
    input_text = serializers.CharField()
    context = serializers.JSONField(required=False)


class WorkflowSerializer(serializers.ModelSerializer):
    """工作流序列化器"""
    created_by_username = serializers.CharField(source='created_by.username', read_only=True, allow_null=True)

    class Meta:
        model = Workflow
        fields = [
            'id', 'name', 'description', 'definition', 'is_active',
            'created_by', 'created_by_username', 'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at', 'created_by_username']


class PluginSerializer(serializers.ModelSerializer):
    """插件序列化器"""
    class Meta:
        model = Plugin
        fields = [
            'id', 'name', 'display_name', 'description', 'version', 'plugin_type',
            'is_installed', 'is_enabled', 'config', 'author', 'icon',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at']


class AgentTemplateSerializer(serializers.ModelSerializer):
    """智能体模板序列化器"""
    created_by_username = serializers.CharField(source='created_by.username', read_only=True, allow_null=True)

    class Meta:
        model = AgentTemplate
        fields = [
            'id', 'name', 'display_name', 'description', 'category', 'tags',
            'preset_config', 'icon', 'is_official', 'is_featured',
            'usage_count', 'rating', 'created_by', 'created_by_username',
            'created_at', 'updated_at'
        ]
        read_only_fields = ['created_at', 'updated_at', 'created_by_username', 'usage_count']
