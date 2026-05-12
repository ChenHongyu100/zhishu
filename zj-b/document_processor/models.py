from django.db import models
from django.utils import timezone
from django.conf import settings


class KnowledgeBase(models.Model):
    """知识库模型"""
    name = models.CharField(max_length=200, verbose_name="知识库名称")
    description = models.TextField(blank=True, verbose_name="描述")
    created_at = models.DateTimeField(default=timezone.now, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")
    
    class Meta:
        verbose_name = "知识库"
        verbose_name_plural = "知识库"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=["created_at"], name="kb_ca_idx"),
            models.Index(fields=["name"], name="kb_name_idx"),
        ]
    
    def __str__(self):
        return self.name


class Document(models.Model):
    """文档模型"""
    knowledge_base = models.ForeignKey(
        KnowledgeBase, 
        on_delete=models.CASCADE, 
        related_name='documents',
        verbose_name="所属知识库"
    )
    name = models.CharField(max_length=200, verbose_name="文档名称")
    file = models.FileField(upload_to='knowledge_base/%Y/%m/%d/', verbose_name="文件")
    file_size = models.IntegerField(default=0, verbose_name="文件大小(字节)")
    status = models.CharField(
        max_length=20,
        choices=[
            ('pending', '待处理'),
            ('processing', '处理中'),
            ('completed', '已完成'),
            ('failed', '失败'),
        ],
        default='pending',
        verbose_name="状态"
    )
    content = models.TextField(blank=True, verbose_name="文档内容")
    created_at = models.DateTimeField(default=timezone.now, verbose_name="上传时间")
    
    class Meta:
        verbose_name = "文档"
        verbose_name_plural = "文档"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=["created_at"], name="doc_ca_idx"),
            models.Index(fields=["status"], name="doc_status_idx"),
            models.Index(fields=["knowledge_base", "created_at"], name="doc_kb_ca_idx"),
            models.Index(fields=["knowledge_base", "status"], name="doc_kb_st_idx"),
        ]
    
    def __str__(self):
        return self.name


class ModelConfig(models.Model):
    """大模型配置"""
    name = models.CharField(max_length=100, verbose_name="模型名称")
    provider = models.CharField(
        max_length=50,
        choices=[
            ('zhipu', '智谱AI'),
            ('openai', 'OpenAI'),
            ('deepseek', 'DeepSeek'),
            ('xfyun', '讯飞星火'),
            ('openrouter', 'OpenRouter'),
            ('moonshot', 'Moonshot'),
            ('siliconflow', 'SiliconFlow'),
            ('custom', '自定义'),
        ],
        verbose_name="提供商"
    )
    api_url = models.CharField(max_length=500, verbose_name="API地址")
    api_key = models.CharField(max_length=500, verbose_name="API密钥")
    model_name = models.CharField(max_length=100, verbose_name="模型标识")
    is_active = models.BooleanField(default=False, verbose_name="是否启用")
    max_tokens = models.IntegerField(default=2000, verbose_name="最大Token数")
    temperature = models.FloatField(default=0.7, verbose_name="温度参数")
    top_p = models.FloatField(default=1.0, verbose_name="top_p")
    presence_penalty = models.FloatField(default=0.0, verbose_name="presence_penalty")
    frequency_penalty = models.FloatField(default=0.0, verbose_name="frequency_penalty")
    extra_headers = models.JSONField(default=dict, blank=True, verbose_name="额外Headers")
    extra_params = models.JSONField(default=dict, blank=True, verbose_name="额外参数")
    created_at = models.DateTimeField(default=timezone.now, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")
    
    class Meta:
        verbose_name = "模型配置"
        verbose_name_plural = "模型配置"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=["created_at"], name="mc_ca_idx"),
            models.Index(fields=["provider"], name="mc_provider_idx"),
            models.Index(fields=["is_active"], name="mc_active_idx"),
            models.Index(fields=["provider", "model_name"], name="mc_p_m_idx"),
        ]
        constraints = [
            models.UniqueConstraint(fields=["provider", "model_name"], name="mc_provider_model_uniq"),
        ]
    
    def __str__(self):
        return f"{self.name} ({self.provider})"
    
    def save(self, *args, **kwargs):
        # 如果设置为启用，仅将同一 provider 的其他配置设为禁用
        # （允许不同厂商各自有一个“当前启用”的配置）
        if self.is_active:
            ModelConfig.objects.filter(
                provider=self.provider,
                is_active=True,
            ).exclude(pk=self.pk).update(is_active=False)
        super().save(*args, **kwargs)


class ModelCatalog(models.Model):
    """可供前端展示/选择的大模型目录（用于超级管理员全局开关）"""

    model_id = models.CharField(max_length=64, unique=True, verbose_name="模型ID")
    name = models.CharField(max_length=100, verbose_name="展示名称")
    provider = models.CharField(max_length=50, verbose_name="提供商")
    icon = models.CharField(max_length=64, blank=True, default="", verbose_name="图标标识")
    description = models.CharField(max_length=255, blank=True, default="", verbose_name="描述")
    sort_order = models.IntegerField(default=0, verbose_name="排序")
    is_visible = models.BooleanField(default=True, verbose_name="是否展出")
    created_at = models.DateTimeField(default=timezone.now, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        verbose_name = "模型目录"
        verbose_name_plural = "模型目录"
        ordering = ["sort_order", "model_id"]
        indexes = [
            models.Index(fields=["is_visible", "sort_order"], name="mcat_vis_sort_idx"),
            models.Index(fields=["provider"], name="mcat_provider_idx"),
        ]
        constraints = [
            models.UniqueConstraint(fields=["model_id"], name="mcat_model_id_uniq"),
        ]

    def __str__(self):
        return f"{self.name} ({self.model_id})"


class MeetingRecord(models.Model):
    """会议记录"""
    title = models.CharField(max_length=200, verbose_name="会议主题")
    date = models.DateTimeField(verbose_name="会议时间", null=True, blank=True)
    location = models.CharField(max_length=200, verbose_name="会议地点", blank=True)
    file = models.FileField(upload_to='meetings/%Y/%m/%d/', verbose_name="会议文件", null=True, blank=True)
    original_text = models.TextField(verbose_name="原始文本", blank=True)
    summary = models.TextField(verbose_name="会议摘要", blank=True)
    status = models.CharField(
        max_length=20,
        choices=[
            ('pending', '待处理'),
            ('processing', '处理中'),
            ('completed', '已完成'),
            ('failed', '失败'),
        ],
        default='pending',
        verbose_name="状态"
    )
    created_at = models.DateTimeField(default=timezone.now, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")
    
    class Meta:
        verbose_name = "会议记录"
        verbose_name_plural = "会议记录"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=["created_at"], name="mr_ca_idx"),
            models.Index(fields=["status", "created_at"], name="mr_st_ca_idx"),
            models.Index(fields=["title"], name="mr_title_idx"),
        ]
    
    def __str__(self):
        return self.title


class MeetingListItem(models.Model):
    """会议记录明细项（第一范式：一行一个值）"""

    class Category(models.TextChoices):
        KEY_POINT = "key_point", "关键要点"
        TASK = "task", "任务清单"
        DECISION = "decision", "决策事项"
        PARTICIPANT = "participant", "参与人员"
        TOPIC = "topic", "讨论主题"
        KEYWORD = "keyword", "关键词"

    meeting = models.ForeignKey(
        MeetingRecord,
        on_delete=models.CASCADE,
        related_name="items",
        verbose_name="所属会议",
    )
    category = models.CharField(max_length=20, choices=Category.choices, verbose_name="类型")
    text = models.TextField(verbose_name="内容")
    position = models.PositiveIntegerField(default=0, verbose_name="顺序")
    created_at = models.DateTimeField(default=timezone.now, verbose_name="创建时间")

    class Meta:
        verbose_name = "会议明细项"
        verbose_name_plural = "会议明细项"
        ordering = ["meeting_id", "category", "position", "id"]
        indexes = [
            models.Index(fields=["meeting", "category", "position"], name="mli_mcp_idx"),
            models.Index(fields=["category"], name="mli_cat_idx"),
        ]

    def __str__(self):
        return f"{self.meeting_id}:{self.category}:{self.position}"


class Agent(models.Model):
    """智能体配置"""
    name = models.CharField(max_length=100, verbose_name="智能体名称")
    type = models.CharField(
        max_length=50,
        choices=[
            ('meeting_assistant', '会议助手'),
            ('document_summarizer', '文档总结助手'),
            ('data_extractor', '数据抽取助手'),
            ('qa_assistant', '问答助手'),
            ('custom', '自定义'),
        ],
        verbose_name="智能体类型"
    )
    description = models.TextField(verbose_name="描述", blank=True)
    avatar = models.CharField(
        max_length=255,
        default='linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
        verbose_name="头像（渐变色）",
        blank=True
    )
    system_prompt = models.TextField(verbose_name="系统提示词")
    welcome_message = models.TextField(
        verbose_name="欢迎消息",
        blank=True,
        help_text="用户首次与智能体对话时的欢迎语"
    )
    knowledge_base_ids = models.JSONField(
        default=list,
        verbose_name="关联的知识库ID列表",
        blank=True
    )
    temperature = models.FloatField(
        default=0.7,
        verbose_name="温度参数",
        help_text="控制生成文本的随机性，范围 0-1"
    )
    max_tokens = models.IntegerField(
        default=4000,
        verbose_name="最大生成token数"
    )
    model_config = models.ForeignKey(
        ModelConfig,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        verbose_name="模型配置"
    )
    is_active = models.BooleanField(default=True, verbose_name="是否启用")
    usage_count = models.IntegerField(default=0, verbose_name="使用次数")
    last_used_at = models.DateTimeField(null=True, blank=True, verbose_name="最后使用时间")
    created_at = models.DateTimeField(default=timezone.now, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        verbose_name = "智能体"
        verbose_name_plural = "智能体"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=["created_at"], name="agent_ca_idx"),
            models.Index(fields=["type"], name="agent_type_idx"),
            models.Index(fields=["is_active"], name="agent_active_idx"),
            models.Index(fields=["usage_count"], name="agent_usage_idx"),
        ]

    def __str__(self):
        return self.name


class ChatRecord(models.Model):
    """模型对话记录（单轮问答）"""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        to_field='user_id',
        db_constraint=False,
        related_name="chat_records",
        verbose_name="用户",
    )
    username = models.CharField(max_length=150, blank=True, default="", verbose_name="用户名")
    region = models.CharField(max_length=64, blank=True, default="", verbose_name="地区")
    question = models.TextField(verbose_name="提问内容")
    answer = models.TextField(blank=True, verbose_name="模型回答")
    model_name = models.CharField(max_length=100, blank=True, verbose_name="模型名称")
    has_file = models.BooleanField(default=False, verbose_name="是否包含文件")
    is_public = models.BooleanField(default=True, verbose_name="是否公开")
    knowledge_bases = models.ManyToManyField(
        KnowledgeBase,
        blank=True,
        related_name="chat_records",
        verbose_name="关联知识库",
    )
    created_at = models.DateTimeField(default=timezone.now, db_index=True, verbose_name="创建时间")

    class Meta:
        verbose_name = "对话记录"
        verbose_name_plural = "对话记录"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["is_public", "created_at"], name="cr_pub_ca_idx"),
            models.Index(fields=["user", "created_at"], name="cr_user_ca_idx"),
            models.Index(fields=["model_name", "created_at"], name="cr_model_ca_idx"),
            models.Index(fields=["region", "created_at"], name="cr_region_ca_idx"),
        ]

    def save(self, *args, **kwargs):
        if self.user_id and (not self.username or self.username == "匿名"):
            self.username = getattr(self.user, "username", "") or ""
        super().save(*args, **kwargs)


class DeepThinkRecord(models.Model):
    """深度思考记录（存储 </think> 内容）"""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        to_field='user_id',
        db_constraint=False,
        related_name="deep_think_records",
        verbose_name="用户",
    )
    chat_record = models.ForeignKey(
        ChatRecord,
        on_delete=models.CASCADE,
        related_name="deep_thinks",
        verbose_name="关联对话",
    )
    question = models.TextField(verbose_name="提问内容")
    think_content = models.TextField(verbose_name="思考过程")
    model_name = models.CharField(max_length=100, blank=True, verbose_name="模型名称")
    created_at = models.DateTimeField(default=timezone.now, verbose_name="创建时间")

    class Meta:
        verbose_name = "深度思考"
        verbose_name_plural = "深度思考"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=["created_at"], name="dtr_ca_idx"),
            models.Index(fields=["user", "created_at"], name="dtr_user_ca_idx"),
            models.Index(fields=["model_name", "created_at"], name="dtr_model_ca_idx"),
        ]


class UserModelAllocation(models.Model):
    """用户模型分配表 - 控制用户可以使用哪些AI模型"""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='model_allocations',
        verbose_name="用户",
        db_index=True
    )
    model_id = models.CharField(
        max_length=64,
        verbose_name="模型ID",
        db_index=True
    )
    assigned_at = models.DateTimeField(
        auto_now_add=True,
        verbose_name="分配时间"
    )
    assigned_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='assigned_models',
        verbose_name="分配者"
    )

    class Meta:
        verbose_name = "用户模型分配"
        verbose_name_plural = "用户模型分配"
        unique_together = [['user', 'model_id']]
        ordering = ['-assigned_at']
        indexes = [
            models.Index(fields=['user', 'model_id'], name='uma_user_model_idx'),
            models.Index(fields=['model_id'], name='uma_model_idx'),
        ]

    def __str__(self):
        return f"{self.user.username} -> {self.model_id}"


class TokenUsage(models.Model):
    """Token 使用记录"""

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='token_usage',
        verbose_name="用户",
        db_index=True
    )
    model_id = models.CharField(max_length=100, verbose_name="模型ID", db_index=True)
    model_name = models.CharField(max_length=100, verbose_name="模型名称")
    input_tokens = models.IntegerField(default=0, verbose_name="输入Tokens")
    output_tokens = models.IntegerField(default=0, verbose_name="输出Tokens")
    total_tokens = models.IntegerField(default=0, verbose_name="总Tokens")
    created_at = models.DateTimeField(default=timezone.now, db_index=True, verbose_name="创建时间")
    date = models.DateField(auto_now_add=True, db_index=True, verbose_name="日期")

    class Meta:
        verbose_name = "Token使用记录"
        verbose_name_plural = "Token使用记录"
        ordering = ["-created_at"]
        indexes = [
            models.Index(fields=['user', '-created_at'], name='tu_user_ca_idx'),
            models.Index(fields=['user', 'date'], name='tu_user_date_idx'),
            models.Index(fields=['model_id', '-created_at'], name='tu_model_ca_idx'),
            models.Index(fields=['date', 'user'], name='tu_date_user_idx'),
        ]

    def __str__(self):
        return f"{self.user.username} - {self.model_name}: {self.total_tokens} tokens"


class Workflow(models.Model):
    """工作流配置"""
    name = models.CharField(max_length=200, verbose_name="工作流名称")
    description = models.TextField(blank=True, verbose_name="描述")
    definition = models.JSONField(default=dict, verbose_name="工作流定义")
    # 定义格式: {"nodes": [...], "edges": [...]}
    is_active = models.BooleanField(default=True, verbose_name="是否启用")
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='workflows',
        verbose_name="创建者"
    )
    created_at = models.DateTimeField(default=timezone.now, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        verbose_name = "工作流"
        verbose_name_plural = "工作流"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=["created_at"], name="wf_ca_idx"),
            models.Index(fields=["is_active"], name="wf_active_idx"),
            models.Index(fields=["created_by"], name="wf_creator_idx"),
        ]

    def __str__(self):
        return self.name


class Plugin(models.Model):
    """插件配置"""
    name = models.CharField(max_length=200, verbose_name="插件名称")
    display_name = models.CharField(max_length=200, verbose_name="显示名称")
    description = models.TextField(blank=True, verbose_name="描述")
    version = models.CharField(max_length=50, default="1.0.0", verbose_name="版本号")
    plugin_type = models.CharField(
        max_length=50,
        choices=[
            ('agent', '智能体插件'),
            ('tool', '工具插件'),
            ('data_source', '数据源插件'),
            ('integration', '集成插件'),
        ],
        default='tool',
        verbose_name="插件类型"
    )
    is_installed = models.BooleanField(default=False, verbose_name="是否已安装")
    is_enabled = models.BooleanField(default=True, verbose_name="是否启用")
    config = models.JSONField(default=dict, blank=True, verbose_name="插件配置")
    author = models.CharField(max_length=100, blank=True, verbose_name="作者")
    icon = models.CharField(max_length=100, blank=True, verbose_name="图标")
    created_at = models.DateTimeField(default=timezone.now, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        verbose_name = "插件"
        verbose_name_plural = "插件"
        ordering = ['-created_at']
        indexes = [
            models.Index(fields=["created_at"], name="plugin_ca_idx"),
            models.Index(fields=["is_installed"], name="plugin_installed_idx"),
            models.Index(fields=["is_enabled"], name="plugin_enabled_idx"),
            models.Index(fields=["plugin_type"], name="plugin_type_idx"),
        ]

    def __str__(self):
        return self.display_name


class AgentTemplate(models.Model):
    """智能体模板"""
    name = models.CharField(max_length=200, verbose_name="模板名称")
    display_name = models.CharField(max_length=200, verbose_name="显示名称")
    description = models.TextField(blank=True, verbose_name="描述")
    category = models.CharField(
        max_length=50,
        choices=[
            ('productivity', '生产力'),
            ('writing', '写作辅助'),
            ('analysis', '数据分析'),
            ('customer_service', '客服助手'),
            ('education', '教育培训'),
            ('development', '开发工具'),
            ('other', '其他'),
        ],
        default='other',
        verbose_name="分类"
    )
    tags = models.JSONField(default=list, blank=True, verbose_name="标签")
    # 预设配置
    preset_config = models.JSONField(default=dict, blank=True, verbose_name="预设配置")
    # 包含: name, type, description, system_prompt, model_config等
    icon = models.CharField(max_length=100, blank=True, verbose_name="图标")
    is_official = models.BooleanField(default=False, verbose_name="是否官方模板")
    is_featured = models.BooleanField(default=False, verbose_name="是否推荐")
    usage_count = models.IntegerField(default=0, verbose_name="使用次数")
    rating = models.FloatField(default=0.0, verbose_name="评分")
    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='created_templates',
        verbose_name="创建者"
    )
    created_at = models.DateTimeField(default=timezone.now, verbose_name="创建时间")
    updated_at = models.DateTimeField(auto_now=True, verbose_name="更新时间")

    class Meta:
        verbose_name = "智能体模板"
        verbose_name_plural = "智能体模板"
        ordering = ['-is_featured', '-usage_count', '-created_at']
        indexes = [
            models.Index(fields=["created_at"], name="template_ca_idx"),
            models.Index(fields=["category"], name="template_category_idx"),
            models.Index(fields=["is_featured"], name="template_featured_idx"),
            models.Index(fields=["is_official"], name="template_official_idx"),
            models.Index(fields=["-usage_count"], name="template_usage_idx"),
        ]

    def __str__(self):
        return self.display_name
