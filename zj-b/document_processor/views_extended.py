"""
扩展视图 - 会议分析、智能体、Word处理等
"""
import os
import logging
from rest_framework import status, viewsets
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework.decorators import action
from django.conf import settings
from django.core.files.storage import default_storage
from django.utils.decorators import method_decorator
from django.views.decorators.csrf import csrf_exempt

from .models import MeetingRecord, MeetingListItem, Agent, ModelCatalog, Workflow, Plugin, AgentTemplate
from .inquiry_logging import log_inquiry
from .serializers import (
    MeetingRecordSerializer,
    MeetingAnalysisSerializer,
    AgentSerializer,
    AgentExecuteSerializer,
    WorkflowSerializer,
    PluginSerializer,
    AgentTemplateSerializer
)
from .meeting_service import MeetingService
from .document_service import DocumentService
from .llm_service import LLMService
from .utils import validate_file_size, validate_file_type

logger = logging.getLogger('document_processor')


@method_decorator(csrf_exempt, name='dispatch')
class MeetingAnalysisView(APIView):
    """会议记录分析视图"""
    permission_classes = [AllowAny]
    
    def post(self, request):
        """分析会议记录"""
        serializer = MeetingAnalysisSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            meeting_service = MeetingService(model_type='zhipu')
            
            # 获取会议文本
            if 'file' in request.FILES:
                # 从文件提取
                uploaded_file = request.FILES['file']
                
                # 文件验证
                is_valid, error_msg = validate_file_size(uploaded_file, max_size_mb=10)
                if not is_valid:
                    return Response({'error': error_msg}, status=status.HTTP_400_BAD_REQUEST)
                
                is_valid, error_msg = validate_file_type(uploaded_file, ['docx', 'pdf', 'txt'])
                if not is_valid:
                    return Response({'error': error_msg}, status=status.HTTP_400_BAD_REQUEST)
                
                # 保存文件
                file_path = default_storage.save(
                    f'meetings/{uploaded_file.name}',
                    uploaded_file
                )
                full_path = os.path.join(settings.MEDIA_ROOT, file_path)
                
                # 分析
                result = meeting_service.analyze_meeting_file(full_path)
                
                # 清理临时文件
                if os.path.exists(full_path):
                    os.remove(full_path)
                
            elif 'text' in request.data:
                # 从文本分析
                meeting_text = request.data['text']
                result = meeting_service.analyze_meeting_text(meeting_text)
            else:
                return Response(
                    {'error': '请提供文件或文本'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # 保存到数据库
            meeting_record = MeetingRecord.objects.create(
                title=request.data.get('title', '未命名会议'),
                date=request.data.get('date'),
                location=request.data.get('location', ''),
                original_text=result.get('original_text', ''),
                summary=result.get('summary', ''),
                status='completed'
            )

            # 第一范式：列表型字段写入明细表
            items = []
            mapping = [
                (MeetingListItem.Category.KEY_POINT, result.get("key_points", [])),
                (MeetingListItem.Category.TASK, result.get("tasks", [])),
                (MeetingListItem.Category.DECISION, result.get("decisions", [])),
                (MeetingListItem.Category.PARTICIPANT, result.get("participants", [])),
                (MeetingListItem.Category.TOPIC, result.get("topics", [])),
                (MeetingListItem.Category.KEYWORD, result.get("keywords", [])),
            ]
            for category, values in mapping:
                for position, value in enumerate(values or []):
                    text = str(value).strip()
                    if not text:
                        continue
                    items.append(
                        MeetingListItem(
                            meeting=meeting_record,
                            category=category,
                            text=text,
                            position=position,
                        )
                    )
            if items:
                MeetingListItem.objects.bulk_create(items, batch_size=1000)
            
            result['meeting_id'] = meeting_record.id
            
            return Response(result, status=status.HTTP_200_OK)
            
        except Exception as e:
            logger.error(f"会议分析失败: {str(e)}", exc_info=True)
            return Response(
                {'error': f'分析失败: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


@method_decorator(csrf_exempt, name='dispatch')
class MeetingExportWordView(APIView):
    """导出会议分析为 Word"""
    permission_classes = [AllowAny]
    
    def post(self, request, meeting_id):
        """导出会议分析结果为 Word"""
        try:
            # 获取会议记录
            meeting = MeetingRecord.objects.get(id=meeting_id)
            
            # 构建分析结果
            analysis_result = {
                'summary': meeting.summary,
                "key_points": list(
                    meeting.items.filter(category=MeetingListItem.Category.KEY_POINT)
                    .order_by("position", "id")
                    .values_list("text", flat=True)
                ),
                "tasks": list(
                    meeting.items.filter(category=MeetingListItem.Category.TASK)
                    .order_by("position", "id")
                    .values_list("text", flat=True)
                ),
                "decisions": list(
                    meeting.items.filter(category=MeetingListItem.Category.DECISION)
                    .order_by("position", "id")
                    .values_list("text", flat=True)
                ),
                "participants": list(
                    meeting.items.filter(category=MeetingListItem.Category.PARTICIPANT)
                    .order_by("position", "id")
                    .values_list("text", flat=True)
                ),
                "topics": list(
                    meeting.items.filter(category=MeetingListItem.Category.TOPIC)
                    .order_by("position", "id")
                    .values_list("text", flat=True)
                ),
                "keywords": list(
                    meeting.items.filter(category=MeetingListItem.Category.KEYWORD)
                    .order_by("position", "id")
                    .values_list("text", flat=True)
                ),
            }
            
            # 生成输出文件名
            output_name = f'meeting_analysis_{meeting_id}.docx'
            output_path = os.path.join(settings.MEDIA_ROOT, 'exports', output_name)
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            # 导出
            meeting_service = MeetingService()
            meeting_service.export_meeting_analysis_to_word(analysis_result, output_path)
            
            return Response({
                'message': '导出成功',
                'file_url': f'/media/exports/{output_name}'
            }, status=status.HTTP_200_OK)
            
        except MeetingRecord.DoesNotExist:
            return Response(
                {'error': '会议记录不存在'},
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            logger.error(f"导出失败: {str(e)}", exc_info=True)
            return Response(
                {'error': f'导出失败: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class MeetingRecordViewSet(viewsets.ModelViewSet):
    """会议记录视图集"""
    queryset = MeetingRecord.objects.all()
    serializer_class = MeetingRecordSerializer
    permission_classes = [AllowAny]
    
    @action(detail=True, methods=['post'])
    def export_word(self, request, pk=None):
        """导出为 Word"""
        meeting = self.get_object()
        
        try:
            analysis_result = {
                'summary': meeting.summary,
                "key_points": list(
                    meeting.items.filter(category=MeetingListItem.Category.KEY_POINT)
                    .order_by("position", "id")
                    .values_list("text", flat=True)
                ),
                "tasks": list(
                    meeting.items.filter(category=MeetingListItem.Category.TASK)
                    .order_by("position", "id")
                    .values_list("text", flat=True)
                ),
                "decisions": list(
                    meeting.items.filter(category=MeetingListItem.Category.DECISION)
                    .order_by("position", "id")
                    .values_list("text", flat=True)
                ),
                "participants": list(
                    meeting.items.filter(category=MeetingListItem.Category.PARTICIPANT)
                    .order_by("position", "id")
                    .values_list("text", flat=True)
                ),
                "topics": list(
                    meeting.items.filter(category=MeetingListItem.Category.TOPIC)
                    .order_by("position", "id")
                    .values_list("text", flat=True)
                ),
                "keywords": list(
                    meeting.items.filter(category=MeetingListItem.Category.KEYWORD)
                    .order_by("position", "id")
                    .values_list("text", flat=True)
                ),
            }
            
            output_name = f'meeting_analysis_{pk}.docx'
            output_path = os.path.join(settings.MEDIA_ROOT, 'exports', output_name)
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            meeting_service = MeetingService()
            meeting_service.export_meeting_analysis_to_word(analysis_result, output_path)
            
            return Response({
                'message': '导出成功',
                'file_url': f'/media/exports/{output_name}'
            })
            
        except Exception as e:
            logger.error(f"导出失败: {str(e)}", exc_info=True)
            return Response(
                {'error': f'导出失败: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


@method_decorator(csrf_exempt, name='dispatch')
class WordProcessView(APIView):
    """Word 文档处理视图"""
    permission_classes = [AllowAny]
    
    def post(self, request):
        """处理 Word 文档"""
        if 'file' not in request.FILES:
            return Response(
                {'error': '请上传文件'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        uploaded_file = request.FILES['file']
        operation = request.data.get('operation', 'summarize')  # summarize, optimize, translate
        
        # 文件验证
        is_valid, error_msg = validate_file_size(uploaded_file, max_size_mb=10)
        if not is_valid:
            return Response({'error': error_msg}, status=status.HTTP_400_BAD_REQUEST)
        
        is_valid, error_msg = validate_file_type(uploaded_file, ['docx'])
        if not is_valid:
            return Response({'error': error_msg}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            # 保存文件
            file_path = default_storage.save(
                f'uploads/{uploaded_file.name}',
                uploaded_file
            )
            full_path = os.path.join(settings.MEDIA_ROOT, file_path)
            
            # 提取文本
            doc_service = DocumentService()
            text = doc_service.extract_text_from_docx(full_path)
            
            # 处理文本
            llm_service = LLMService(model_type='zhipu')
            
            if operation == 'summarize':
                processed_text = llm_service.summarize(text)
                title = '文档摘要'
            elif operation == 'optimize':
                processed_text = llm_service.optimize_document(text)
                title = '优化后的文档'
            elif operation == 'translate':
                target_lang = request.data.get('target_lang', 'en')
                processed_text = llm_service.translate(text, target_lang)
                title = '翻译结果'
            else:
                return Response(
                    {'error': f'不支持的操作: {operation}'},
                    status=status.HTTP_400_BAD_REQUEST
                )
            
            # 生成新的 Word 文档
            output_name = f'processed_{uploaded_file.name}'
            output_path = os.path.join(settings.MEDIA_ROOT, 'processed', output_name)
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            
            doc_service.create_word_document(processed_text, output_path, title=title)
            
            # 清理临时文件
            if os.path.exists(full_path):
                os.remove(full_path)
            
            return Response({
                'message': '处理成功',
                'operation': operation,
                'output_file': f'/media/processed/{output_name}',
                'preview': processed_text[:500]
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            logger.error(f"Word 处理失败: {str(e)}", exc_info=True)
            return Response(
                {'error': f'处理失败: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class AgentViewSet(viewsets.ModelViewSet):
    """智能体视图集"""
    queryset = Agent.objects.all()
    serializer_class = AgentSerializer
    permission_classes = [AllowAny]

    def perform_create(self, serializer):
        """创建智能体时自动设置创建者"""
        if self.request.user.is_authenticated:
            serializer.save(created_by=self.request.user)
        else:
            serializer.save()

    @action(detail=True, methods=['post'])
    def execute(self, request, pk=None):
        """执行智能体任务"""
        from django.utils import timezone
        agent = self.get_object()

        # 更新使用统计
        agent.usage_count += 1
        agent.last_used_at = timezone.now()
        agent.save(update_fields=['usage_count', 'last_used_at'])

        serializer = AgentExecuteSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        input_text = serializer.validated_data['input_text']
        context = serializer.validated_data.get('context', {})

        try:
            # 获取模型配置
            model_type = 'zhipu'
            if agent.model_config:
                model_type = agent.model_config.provider

            llm_service = LLMService(model_type=model_type)

            # 构建消息
            messages = [
                {"role": "system", "content": agent.system_prompt},
                {"role": "user", "content": input_text}
            ]

            # 如果有上下文，添加到消息中
            if context:
                context_str = "\n".join([f"{k}: {v}" for k, v in context.items()])
                messages.insert(1, {"role": "system", "content": f"上下文信息：\n{context_str}"})

            # 执行
            result = llm_service.chat(messages)

            return Response({
                'agent_name': agent.name,
                'agent_type': agent.type,
                'input': input_text,
                'output': result
            }, status=status.HTTP_200_OK)

        except Exception as e:
            logger.error(f"智能体执行失败: {str(e)}", exc_info=True)
            return Response(
                {'error': f'执行失败: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

    @action(detail=False, methods=['get'])
    def presets(self, request):
        """获取预设智能体"""
        presets = [
            {
                'name': '会议助手',
                'type': 'meeting_assistant',
                'description': '分析会议记录，提取关键信息',
                'system_prompt': '你是一个专业的会议记录分析助手，擅长提取会议要点、任务和决策。'
            },
            {
                'name': '文档总结助手',
                'type': 'document_summarizer',
                'description': '总结文档内容，生成摘要',
                'system_prompt': '你是一个专业的文档总结助手，擅长提炼文档核心内容。'
            },
            {
                'name': '数据抽取助手',
                'type': 'data_extractor',
                'description': '从文本中抽取结构化数据',
                'system_prompt': '你是一个数据抽取专家，擅长从非结构化文本中提取结构化信息。'
            },
            {
                'name': '问答助手',
                'type': 'qa_assistant',
                'description': '基于知识库回答问题',
                'system_prompt': '你是一个知识库问答助手，基于提供的文档内容准确回答问题。'
            }
        ]

        return Response(presets)

    @action(detail=False, methods=['get'])
    def statistics(self, request):
        """获取智能体统计数据"""
        from django.db.models import Count, Sum, Q
        from django.utils import timezone
        from datetime import timedelta

        # 总智能体数
        total_agents = Agent.objects.count()

        # 活跃智能体数
        active_agents = Agent.objects.filter(is_active=True).count()

        # 总对话次数（所有智能体的使用次数总和）
        total_conversations = Agent.objects.aggregate(
            total=Sum('usage_count')
        )['total'] or 0

        # 今日调用次数（今天使用过的智能体次数）
        today = timezone.now().date()
        today_calls = Agent.objects.filter(
            last_used_at__date=today
        ).aggregate(
            total=Sum('usage_count')
        )['total'] or 0

        # 按类型统计
        type_stats = Agent.objects.values('type').annotate(
            count=Count('id'),
            active=Count('id', filter=Q(is_active=True))
        ).order_by('-count')

        return Response({
            'totalAgents': total_agents,
            'activeAgents': active_agents,
            'totalConversations': total_conversations,
            'todayCalls': today_calls,
            'typeStats': list(type_stats)
        })


@method_decorator(csrf_exempt, name='dispatch')
class LLMChatView(APIView):
    """LLM 对话视图（统一接口）"""
    permission_classes = [AllowAny]
    
    def post(self, request):
        """LLM 对话"""
        message = request.data.get('message', '').strip()
        model_type = request.data.get('model_type', 'zhipu')
        temperature = request.data.get('temperature', 0.7)
        max_tokens = request.data.get('max_tokens', 2000)
        nickname = (request.data.get('nickname') or '').strip()
        region = (request.data.get('region') or '').strip()

        if (not nickname or nickname == "匿名") and getattr(request.user, "is_authenticated", False):
            nickname = getattr(request.user, "username", "") or "匿名"

        payload_user_id = request.data.get("user_id") or request.data.get("userId")

        try:
            catalog = ModelCatalog.objects.get(model_id=str(model_type).strip())
        except ModelCatalog.DoesNotExist:
            catalog = None
        if catalog and not catalog.is_visible:
            return Response(
                {"error": "该模型已被超级管理员关闭，暂不可用"},
                status=status.HTTP_403_FORBIDDEN,
            )
        
        if not message:
            return Response(
                {'error': '请提供消息内容'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            llm_service = LLMService(model_type=model_type)
            
            messages = [
                {"role": "user", "content": message}
            ]
            
            # 如果有系统提示词
            if 'system_prompt' in request.data:
                messages.insert(0, {"role": "system", "content": request.data['system_prompt']})
            
            result = llm_service.chat(messages, temperature=temperature, max_tokens=max_tokens)

            log_inquiry(
                user=request.user,
                user_id=getattr(request.user, "user_id", None) or payload_user_id,
                nickname=nickname or "匿名",
                region=region or "",
                question=message,
                answer=result,
                model=str(model_type),
                knowledge_base_ids=[],
                has_file=False,
                deep_think=False,
                is_public=True,
            )
            
            return Response({
                'message': message,
                'reply': result,
                'model_type': model_type
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            logger.error(f"LLM 对话失败: {str(e)}", exc_info=True)
            return Response(
                {'error': f'对话失败: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class WorkflowViewSet(viewsets.ModelViewSet):
    """工作流视图集"""
    queryset = Workflow.objects.all()
    serializer_class = WorkflowSerializer
    permission_classes = [AllowAny]

    def perform_create(self, serializer):
        """创建工作流时自动设置创建者"""
        if self.request.user.is_authenticated:
            serializer.save(created_by=self.request.user)
        else:
            serializer.save()

    @action(detail=True, methods=['post'])
    def execute(self, request, pk=None):
        """执行工作流"""
        workflow = self.get_object()
        input_data = request.data.get('input', {})

        try:
            # TODO: 实现工作流执行逻辑
            # 这里需要根据 workflow.definition 中的节点和边来执行工作流
            return Response({
                'workflow_id': workflow.id,
                'workflow_name': workflow.name,
                'status': 'executed',
                'output': input_data
            }, status=status.HTTP_200_OK)
        except Exception as e:
            logger.error(f"工作流执行失败: {str(e)}", exc_info=True)
            return Response(
                {'error': f'执行失败: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class PluginViewSet(viewsets.ModelViewSet):
    """插件视图集"""
    queryset = Plugin.objects.all()
    serializer_class = PluginSerializer
    permission_classes = [AllowAny]

    @action(detail=True, methods=['post'])
    def install(self, request, pk=None):
        """安装插件"""
        plugin = self.get_object()
        plugin.is_installed = True
        plugin.save()
        serializer = self.get_serializer(plugin)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def uninstall(self, request, pk=None):
        """卸载插件"""
        plugin = self.get_object()
        plugin.is_installed = False
        plugin.save()
        serializer = self.get_serializer(plugin)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def enable(self, request, pk=None):
        """启用插件"""
        plugin = self.get_object()
        plugin.is_enabled = True
        plugin.save()
        serializer = self.get_serializer(plugin)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def disable(self, request, pk=None):
        """禁用插件"""
        plugin = self.get_object()
        plugin.is_enabled = False
        plugin.save()
        serializer = self.get_serializer(plugin)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def installed(self, request):
        """获取已安装的插件列表"""
        installed = self.queryset.filter(is_installed=True)
        serializer = self.get_serializer(installed, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def marketplace(self, request):
        """获取插件市场列表"""
        marketplace_plugins = self.queryset.all()
        serializer = self.get_serializer(marketplace_plugins, many=True)
        return Response(serializer.data)


class AgentTemplateViewSet(viewsets.ModelViewSet):
    """智能体模板视图集"""
    queryset = AgentTemplate.objects.all()
    serializer_class = AgentTemplateSerializer
    permission_classes = [AllowAny]

    @action(detail=True, methods=['post'])
    def use(self, request, pk=None):
        """使用模板创建智能体"""
        template = self.get_object()

        # 增加使用次数
        template.usage_count += 1
        template.save(update_fields=['usage_count'])

        # 根据模板创建智能体
        preset_config = template.preset_config
        agent_data = {
            'name': preset_config.get('name', f"{template.display_name} 副本"),
            'type': preset_config.get('type', 'custom'),
            'description': preset_config.get('description', template.description),
            'system_prompt': preset_config.get('system_prompt', ''),
            'is_active': True
        }

        # 如果指定了模型配置，关联它
        model_config_id = preset_config.get('model_config_id')
        if model_config_id:
            agent_data['model_config_id'] = model_config_id

        serializer = AgentSerializer(data=agent_data)
        if serializer.is_valid():
            agent = serializer.save()
            return Response({
                'template_id': template.id,
                'template_name': template.display_name,
                'agent': AgentSerializer(agent).data
            }, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    @action(detail=False, methods=['get'])
    def featured(self, request):
        """获取推荐的模板"""
        featured = self.queryset.filter(is_featured=True)
        serializer = self.get_serializer(featured, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def official(self, request):
        """获取官方模板"""
        official = self.queryset.filter(is_official=True)
        serializer = self.get_serializer(official, many=True)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def categories(self, request):
        """获取所有分类"""
        categories = [
            {'value': 'productivity', 'label': '生产力'},
            {'value': 'writing', 'label': '写作辅助'},
            {'value': 'analysis', 'label': '数据分析'},
            {'value': 'customer_service', 'label': '客服助手'},
            {'value': 'education', 'label': '教育培训'},
            {'value': 'development', 'label': '开发工具'},
            {'value': 'other', 'label': '其他'},
        ]
        return Response(categories)
