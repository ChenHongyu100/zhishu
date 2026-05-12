from django.urls import path, include
from rest_framework.routers import DefaultRouter
from rest_framework_simplejwt.views import TokenRefreshView
from .views import (
    DocumentProcessView,
    AIAnalysisView,
    ChatView,
    StreamChatView,
    KnowledgeBaseViewSet,
    DocumentViewSet,
    ModelConfigViewSet,
    VectorSearchView,
    RAGQueryView,
    VectorCollectionView,
    VectorDocumentView,
    TokenUsageView,
    TokenUsageRecordView
)
from .views_extended import (
    MeetingAnalysisView,
    MeetingExportWordView,
    MeetingRecordViewSet,
    WordProcessView,
    AgentViewSet,
    LLMChatView,
    WorkflowViewSet,
    PluginViewSet,
    AgentTemplateViewSet
)
from .auth_views import register, login, logout, user_info
from .admin_views import (
    admin_user_list,
    grant_admin_role,
    set_user_roles,
    model_catalog_list,
    admin_model_catalog_list,
    admin_set_model_visibility,
    admin_user_model_allocations,
    admin_assign_model_to_user,
    admin_revoke_model_from_user,
    admin_set_user_models,
    user_available_models,
    admin_user_token_usage,
    admin_user_knowledge_bases,
)

app_name = 'document_processor'

router = DefaultRouter()
router.register(r'knowledge-bases', KnowledgeBaseViewSet, basename='knowledge-base')
router.register(r'documents', DocumentViewSet, basename='document')
router.register(r'model-configs', ModelConfigViewSet, basename='model-config')
router.register(r'meetings', MeetingRecordViewSet, basename='meeting')
router.register(r'agents', AgentViewSet, basename='agent')
router.register(r'workflows', WorkflowViewSet, basename='workflow')
router.register(r'plugins', PluginViewSet, basename='plugin')
router.register(r'templates', AgentTemplateViewSet, basename='template')

urlpatterns = [
    # 用户认证
    # path('auth/register/', register, name='register'),  # 禁用注册功能
    path('auth/login/', login, name='login'),
    path('auth/logout/', logout, name='logout'),
    path('auth/user/', user_info, name='user-info'),
    path('auth/token/refresh/', TokenRefreshView.as_view(), name='token-refresh'),

    # 超级管理员：权限管理
    path('admin/users/', admin_user_list, name='admin-user-list'),
    path('admin/users/grant-admin/', grant_admin_role, name='admin-grant-admin'),
    path('admin/users/set-roles/', set_user_roles, name='admin-set-user-roles'),
    # 超级管理员：用户模型分配管理
    path('admin/users/model-allocations/', admin_user_model_allocations, name='admin-user-model-allocations'),
    path('admin/users/assign-model/', admin_assign_model_to_user, name='admin-assign-model'),
    path('admin/users/revoke-model/', admin_revoke_model_from_user, name='admin-revoke-model'),
    path('admin/users/set-models/', admin_set_user_models, name='admin-set-user-models'),
    # 超级管理员：用户用量统计和知识库
    path('admin/users/token-usage/', admin_user_token_usage, name='admin-user-token-usage'),
    path('admin/users/knowledge-bases/', admin_user_knowledge_bases, name='admin-user-knowledge-bases'),

    # 模型目录（全局展出开关）
    path('models/available/', user_available_models, name='user-available-models'),
    path('models/', model_catalog_list, name='model-catalog-list'),
    path('admin/models/', admin_model_catalog_list, name='admin-model-catalog-list'),
    path('admin/models/set-visibility/', admin_set_model_visibility, name='admin-set-model-visibility'),
    
    # 文档处理
    path('process/', DocumentProcessView.as_view(), name='process'),
    path('analyze/', AIAnalysisView.as_view(), name='analyze'),
    path('chat/', ChatView.as_view(), name='chat'),
    path('chat/stream/', StreamChatView.as_view(), name='chat-stream'),
    
    # 向量数据库
    path('vector/search/', VectorSearchView.as_view(), name='vector-search'),
    path('vector/rag/', RAGQueryView.as_view(), name='rag-query'),
    path('vector/collections/', VectorCollectionView.as_view(), name='vector-collections'),
    path('vector/documents/', VectorDocumentView.as_view(), name='vector-documents'),
    
    # 会议记录分析
    path('meeting/analyze/', MeetingAnalysisView.as_view(), name='meeting-analyze'),
    path('meeting/<int:meeting_id>/export-word/', MeetingExportWordView.as_view(), name='meeting-export-word'),
    
    # Word 处理
    path('word/process/', WordProcessView.as_view(), name='word-process'),
    
    # LLM 统一接口
    path('llm/chat/', LLMChatView.as_view(), name='llm-chat'),

    # Token 使用统计
    path('token-usage/', TokenUsageView.as_view(), name='token-usage'),
    path('token-usage/record/', TokenUsageRecordView.as_view(), name='token-usage-record'),
    
    # ViewSet 路由
    path('', include(router.urls)),
]
