import os
import docx
import logging
from rest_framework import status, viewsets
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import AllowAny
from rest_framework.decorators import action
from django.db.models import Count, Sum
from django.db.models.functions import Coalesce
from django.conf import settings
from django.core.files.storage import default_storage
from django.views.decorators.csrf import csrf_exempt
from django.utils.decorators import method_decorator
from .models import KnowledgeBase, Document, ModelConfig, ModelCatalog, UserModelAllocation, TokenUsage
from .inquiry_logging import log_inquiry
from .utils import validate_file_size, validate_file_type

# 获取日志记录器
logger = logging.getLogger('document_processor')


def resolve_model_selection(selected_model):
    """
    Resolve a UI-selected model id to (model_id, provider, model_name_override, catalog).

    - If `selected_model` starts with 'custom_', extract provider and config_id:
      Format: custom_{provider}_{config_id}
      Returns (model_id, provider, model_name_override, catalog) where catalog=None
    - If `selected_model` exists in ModelCatalog and `model_id != provider`, treat it as a concrete model name.
    - If `model_id == provider` (legacy provider-style ids), keep model_name_override=None and use provider config's model_name.
    - If not in catalog, treat the incoming value as a legacy provider key.
    """
    model_id = str(selected_model or "").strip() or "zhipu"

    # 处理自定义模型 ID：custom_{provider}_{config_id}
    if model_id.startswith('custom_'):
        parts = model_id.split('_')
        if len(parts) >= 3:
            provider = parts[1]  # custom_{provider}_{config_id} 中的 provider
            # 返回格式：model_id 保持完整，provider 提取出来，catalog=None
            return model_id, provider, None, None
        else:
            # 格式不正确，当作普通模型处理
            return model_id, model_id, None, None

    try:
        catalog = ModelCatalog.objects.get(model_id=model_id)
    except ModelCatalog.DoesNotExist:
        return model_id, model_id, None, None

    provider = str(getattr(catalog, "provider", "") or "").strip() or model_id
    model_name_override = model_id if model_id != provider else None
    return model_id, provider, model_name_override, catalog

from .serializers import (
    ModelConfigSerializer,
    KnowledgeBaseSerializer,
    DocumentSerializer,
    DocumentUploadSerializer,
    DocumentProcessResultSerializer,
    AIAnalysisSerializer,
    AIAnalysisResultSerializer,
    ChatMessageSerializer,
    ChatResponseSerializer
)
from .services import DocumentProcessorService
from .vector_service import VectorDatabaseService


@method_decorator(csrf_exempt, name='dispatch')
class DocumentProcessView(APIView):
    """文档处理视图"""
    permission_classes = [AllowAny]
    
    def post(self, request):
        """处理上传的文档"""
        serializer = DocumentUploadSerializer(data=request.data)
        if not serializer.is_valid():
            logger.warning(f"文档上传验证失败: {serializer.errors}")
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        uploaded_file = serializer.validated_data['file']
        
        # 文件大小验证
        is_valid, error_msg = validate_file_size(uploaded_file, max_size_mb=10)
        if not is_valid:
            logger.warning(f"文件过大: {uploaded_file.name}, 大小: {uploaded_file.size}")
            return Response({'error': error_msg}, status=status.HTTP_400_BAD_REQUEST)
        
        # 文件类型验证
        is_valid, error_msg = validate_file_type(uploaded_file, ['docx'])
        if not is_valid:
            logger.warning(f"不支持的文件类型: {uploaded_file.name}")
            return Response({'error': error_msg}, status=status.HTTP_400_BAD_REQUEST)
        
        # 保存上传的文件
        file_path = default_storage.save(
            f'uploads/{uploaded_file.name}',
            uploaded_file
        )
        full_path = os.path.join(settings.MEDIA_ROOT, file_path)
        logger.info(f"文档上传成功: {uploaded_file.name}, 路径: {full_path}")
        
        # 生成输出文件路径
        base_name = os.path.basename(uploaded_file.name)
        output_name = f'处理后_{base_name}'
        output_path = os.path.join(settings.MEDIA_ROOT, 'processed', output_name)
        
        # 确保输出目录存在
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        
        try:
            # 处理文档
            logger.info(f"开始处理文档: {uploaded_file.name}")
            service = DocumentProcessorService()
            result = service.process_document(full_path, output_path)
            
            # 添加输出文件路径到结果
            result['output_file'] = f'/media/processed/{output_name}'
            
            # 清理上传的临时文件
            if os.path.exists(full_path):
                os.remove(full_path)
            
            logger.info(f"文档处理成功: {uploaded_file.name}, 替换数: {result['replaced_count']}")
            
            result_serializer = DocumentProcessResultSerializer(data=result)
            if result_serializer.is_valid():
                return Response(result_serializer.data, status=status.HTTP_200_OK)
            return Response(result_serializer.errors, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
        except docx.opc.exceptions.PackageNotFoundError:
            logger.error(f"文档格式错误: {uploaded_file.name}")
            self._cleanup_files(full_path, output_path)
            return Response(
                {'error': '文档格式错误，请确保是有效的.docx文件'},
                status=status.HTTP_400_BAD_REQUEST
            )
        except PermissionError as e:
            logger.error(f"文件权限错误: {str(e)}")
            self._cleanup_files(full_path, output_path)
            return Response(
                {'error': '文件访问权限错误'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        except Exception as e:
            logger.error(f"文档处理失败: {uploaded_file.name}, 错误: {str(e)}", exc_info=True)
            self._cleanup_files(full_path, output_path)
            return Response(
                {'error': f'处理文档时出错: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    def _cleanup_files(self, *file_paths):
        """清理临时文件"""
        for file_path in file_paths:
            if file_path and os.path.exists(file_path):
                try:
                    os.remove(file_path)
                    logger.info(f"清理临时文件: {file_path}")
                except Exception as e:
                    logger.warning(f"清理文件失败: {file_path}, 错误: {str(e)}")


@method_decorator(csrf_exempt, name='dispatch')
class AIAnalysisView(APIView):
    """AI分析视图"""
    permission_classes = [AllowAny]
    
    def post(self, request):
        """使用AI分析文档"""
        serializer = AIAnalysisSerializer(data=request.data)
        if not serializer.is_valid():
            logger.warning(f"AI分析验证失败: {serializer.errors}")
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        uploaded_file = serializer.validated_data['file']
        
        # 文件验证
        is_valid, error_msg = validate_file_size(uploaded_file, max_size_mb=10)
        if not is_valid:
            logger.warning(f"AI分析文件过大: {uploaded_file.name}")
            return Response({'error': error_msg}, status=status.HTTP_400_BAD_REQUEST)
        
        is_valid, error_msg = validate_file_type(uploaded_file, ['docx'])
        if not is_valid:
            logger.warning(f"AI分析不支持的文件类型: {uploaded_file.name}")
            return Response({'error': error_msg}, status=status.HTTP_400_BAD_REQUEST)
        
        # 保存上传的文件
        file_path = default_storage.save(
            f'uploads/{uploaded_file.name}',
            uploaded_file
        )
        full_path = os.path.join(settings.MEDIA_ROOT, file_path)
        logger.info(f"开始AI分析: {uploaded_file.name}")
        
        try:
            # AI分析
            service = DocumentProcessorService()
            analysis_result = service.analyze_with_ai(full_path)
            
            # 清理上传的临时文件
            if os.path.exists(full_path):
                os.remove(full_path)
            
            logger.info(f"AI分析成功: {uploaded_file.name}")
            
            result_serializer = AIAnalysisResultSerializer(data={'analysis': analysis_result})
            if result_serializer.is_valid():
                return Response(result_serializer.data, status=status.HTTP_200_OK)
            return Response(result_serializer.errors, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
        except docx.opc.exceptions.PackageNotFoundError:
            logger.error(f"AI分析文档格式错误: {uploaded_file.name}")
            self._cleanup_files(full_path)
            return Response(
                {'error': '文档格式错误，请确保是有效的.docx文件'},
                status=status.HTTP_400_BAD_REQUEST
            )
        except Exception as e:
            logger.error(f"AI分析失败: {uploaded_file.name}, 错误: {str(e)}", exc_info=True)
            self._cleanup_files(full_path)
            return Response(
                {'error': f'AI分析时出错: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )



@method_decorator(csrf_exempt, name='dispatch')
class ChatView(APIView):
    """聊天对话视图"""
    permission_classes = [AllowAny]

    def _is_model_visible(self, model_id: str) -> bool:
        """若模型在目录中存在且被关闭，则禁止使用；未收录的模型保持兼容放行。"""
        model_id = str(model_id or "").strip()
        if not model_id:
            return True
        try:
            catalog = ModelCatalog.objects.get(model_id=model_id)
        except ModelCatalog.DoesNotExist:
            return True
        return bool(catalog.is_visible)
    
    def get_active_model_config(self, provider: str = "zhipu"):
        """获取指定 provider 当前启用的模型配置（每厂商各自一份）"""
        provider = str(provider or "").strip() or "zhipu"
        config = ModelConfig.objects.filter(provider=provider, is_active=True).first()
        if config:
            return {
                'name': config.name,
                'api_url': config.api_url,
                'api_key': config.api_key,
                'model_name': config.model_name,
                'max_tokens': config.max_tokens,
                'temperature': config.temperature,
                'top_p': config.top_p,
                'presence_penalty': config.presence_penalty,
                'frequency_penalty': config.frequency_penalty,
                'extra_headers': config.extra_headers,
                'extra_params': config.extra_params,
            }
        # 如果没有配置，使用环境变量
        return {
            'name': provider,
            'api_url': settings.SF_DEEPSEEK_API_URL,
            'api_key': settings.SF_DEEPSEEK_API_KEY,
            'model_name': settings.SF_MODEL_NAME,
            'max_tokens': 1000,
            'temperature': 0.7,
            'top_p': 1.0,
            'presence_penalty': 0.0,
            'frequency_penalty': 0.0,
            'extra_headers': {},
            'extra_params': {},
        }
    
    def _rag_chat(self, message, knowledge_base_ids, selected_model, rag_top_k=5, rag_max_chunks=8, use_hybrid=True):
        """使用RAG模式进行对话

        Args:
            message: 用户消息
            knowledge_base_ids: 知识库ID列表
            selected_model: 选择的模型

        Returns:
            tuple: (AI回复, input_tokens, output_tokens, model_id, model_display_name)
        """
        # Token 使用量统计
        input_tokens = 0
        output_tokens = 0
        used_model_id = str(selected_model or "").strip() or "unknown"
        used_model_display_name = used_model_id
        from .vector_service import VectorDatabaseService
        
        try:
            vector_service = VectorDatabaseService()
            
            # 从所有选中的知识库中检索相关内容
            all_contexts = []
            all_sources = []
            
            for kb_id in knowledge_base_ids:
                try:
                    collection_name = f"kb_{kb_id}"
                    
                    # 执行检索（默认混合检索：向量 + BM25）
                    if use_hybrid:
                        search_results = vector_service.hybrid_search(
                            collection_name,
                            message,
                            top_k=rag_top_k,
                            filter_metadata={'knowledge_base_id': str(kb_id)}
                        )
                    else:
                        search_results = vector_service.search(
                            collection_name,
                            message,
                            top_k=rag_top_k,
                            filter_metadata={'knowledge_base_id': str(kb_id)}
                        )
                    
                    # 收集上下文
                    for result in search_results:
                        if result.get('text'):
                            text_preview = result['text'][:100] + '...' if len(result['text']) > 100 else result['text']
                            logger.info(f"✓ 检索到内容预览: {text_preview}")
                            all_contexts.append(result['text'])
                            all_sources.append({
                                'kb_id': kb_id,
                                'document': result.get('metadata', {}).get('filename', '未知文档'),
                                'score': result.get('score', 0)
                            })
                    
                    logger.info(f"✓ 从知识库 {kb_id} 检索到 {len(search_results)} 条相关内容")
                    
                except Exception as e:
                    logger.warning(f"从知识库 {kb_id} 检索失败: {str(e)}")
                    continue
            
            # 如果没有检索到相关内容
            if not all_contexts:
                logger.warning("未从知识库中检索到相关内容")
                return (
                    "⚠️ 抱歉，在选中的知识库中没有找到与您问题相关的内容。请尝试：\n1. 调整问题的表述\n2. 检查知识库中是否已上传相关文档\n3. 或者取消选择知识库进行普通对话",
                    0,
                    0,
                    used_model_id,
                    used_model_display_name,
                )
            
            # 构建RAG提示词 - 使用更多上下文
            max_chunks = max(1, min(int(rag_max_chunks), 20))
            context_text = "\n\n".join([f"[文档片段 {i+1}]\n{ctx}" for i, ctx in enumerate(all_contexts[:max_chunks])])
            logger.info(f"✓ 构建RAG提示词，上下文长度: {len(context_text)}, 片段数: {min(len(all_contexts), max_chunks)}")
            
            rag_prompt = f"""以下是你的唯一知识库文档内容（全文附后）。请严格按照以下规则回答用户问题：

【知识库文档内容】
{context_text}

【用户问题】
{message}

【回答规则】
1. 优先级：仅以上述知识库内容为依据，不引用任何外部知识、常识或其他来源的信息
2. 检索要求：必须定位到文档中的具体段落或条款，不遗漏关键条件（如时间限制、金额上限、审批流程等）
3. 数字精准：提取原文中的天数、金额、比例等数字，精准复述，不篡改、不模糊表述
4. 回答结构：
   ① 结论：直接回应用户核心问题
   ② 依据：引用知识库具体内容（格式："根据文档内容：「原文关键段落」"）
   ③ 补充：结合规则给出实操建议（若适用）
5. 边界约束：知识库中未提及的内容，直接告知"根据当前知识库文档，暂无关于「XX」的明确信息，建议进一步咨询相关部门"，不得编造信息或主观推测
6. 多条件处理：若用户问题包含多个场景或条件，需分别对应文档不同部分，逐一回应，不混淆规则
7. 细节处理：涉及"工作日"默认不含周末及法定节假日，涉及数字、流程等关键信息需完整呈现，不省略限制条件

请基于以上规则，精准回应用户问题。"""
            
            # RAG模式的系统提示（包含思维链指示）
            rag_system_prompt = """你是一个专业的知识库问答助手。你的职责是严格基于提供的知识库文档内容回答问题，不引用外部知识，不编造信息。你会精准定位文档中的关键信息，包括数字、条款、流程等细节，并以结构化的方式呈现答案。对于知识库中未提及的内容，你会明确告知用户并建议咨询相关部门。

【重要】回答格式要求：
- 在回答问题之前，请先在 <think></think> 标签内展示你的思考过程
- 思考过程应包括：分析用户问题、在知识库中定位相关内容、梳理关键信息
- 思考完成后，在标签外给出最终的结构化答案

示例格式：
<think>
用户询问的是...
在知识库中找到以下相关内容：
1. 文档片段X提到...
2. 文档片段Y说明...
综合分析...
</think>

            【结论】...
            【依据】根据文档内容：「...」
            【建议】..."""

            # 根据选择的模型调用LLM
            model_id, provider, model_name_override, _catalog = resolve_model_selection(selected_model)
            used_model_display_name = provider or model_id or used_model_display_name

            if provider == 'xfyun':
                # 讯飞星火（支持 token 统计）
                # 尝试从模型配置中获取 model_name，否则使用 model_name_override 或默认值
                xfyun_config = ModelConfig.objects.filter(provider="xfyun").order_by("-is_active", "-updated_at", "-id").first()
                if xfyun_config:
                    used_model_id = model_name_override or xfyun_config.model_name
                    used_model_display_name = xfyun_config.name or "讯飞星火"
                else:
                    used_model_id = model_name_override or "spark"
                    used_model_display_name = "讯飞星火"
                xfyun_result = self.call_xfyun_spark(rag_prompt)
                # 兼容返回值：可能是元组 (reply, input_tokens, output_tokens) 或仅 reply
                if isinstance(xfyun_result, tuple):
                    reply, input_tokens, output_tokens = xfyun_result
                    logger.info(f"RAG Token使用 (xfyun): input={input_tokens}, output={output_tokens}")
                else:
                    reply = xfyun_result
            elif provider == 'moonshot':
                from openai import OpenAI
                # 尝试从模型配置中获取配置，否则使用环境变量
                moonshot_config = ModelConfig.objects.filter(provider="moonshot").order_by("-is_active", "-updated_at", "-id").first()
                if moonshot_config:
                    base_url = moonshot_config.api_url
                    api_key = moonshot_config.api_key
                    used_model_id = model_name_override or moonshot_config.model_name
                    used_model_display_name = moonshot_config.name or used_model_id
                else:
                    base_url = settings.MOONSHOT_API_URL.replace('/chat/completions', '')
                    api_key = settings.MOONSHOT_API_KEY
                    used_model_id = model_name_override or settings.MOONSHOT_MODEL_NAME
                    used_model_display_name = used_model_id

                client = OpenAI(base_url=base_url, api_key=api_key)

                response = client.chat.completions.create(
                    model=used_model_id,
                    messages=[
                        {"role": "system", "content": rag_system_prompt},
                        {"role": "user", "content": rag_prompt}
                    ],
                    max_tokens=2000,
                    temperature=0.2
                )
                reply = response.choices[0].message.content
                # 提取 token 使用量
                if hasattr(response, 'usage') and response.usage:
                    input_tokens = response.usage.prompt_tokens or 0
                    output_tokens = response.usage.completion_tokens or 0
                    logger.info(f"RAG Token使用 (moonshot): input={input_tokens}, output={output_tokens}")
            elif provider == 'openrouter':
                from openai import OpenAI

                extra_headers = {}
                if settings.OPENROUTER_SITE_URL:
                    extra_headers["HTTP-Referer"] = settings.OPENROUTER_SITE_URL
                if settings.OPENROUTER_SITE_NAME:
                    extra_headers["X-Title"] = settings.OPENROUTER_SITE_NAME

                client = OpenAI(
                    base_url=settings.OPENROUTER_API_URL,
                    api_key=settings.OPENROUTER_API_KEY
                )
                used_model_id = model_name_override or settings.OPENROUTER_MODEL_NAME
                used_model_display_name = used_model_id

                response = client.chat.completions.create(
                    model=used_model_id,
                    messages=[
                        {"role": "system", "content": rag_system_prompt},
                        {"role": "user", "content": rag_prompt}
                    ],
                    max_tokens=4000,
                    temperature=0.2,
                    extra_headers=extra_headers if extra_headers else None
                )
                reply = response.choices[0].message.content
                # 提取 token 使用量
                if hasattr(response, 'usage') and response.usage:
                    input_tokens = response.usage.prompt_tokens or 0
                    output_tokens = response.usage.completion_tokens or 0
                    logger.info(f"RAG Token使用 (openrouter): input={input_tokens}, output={output_tokens}")
            elif provider == 'siliconflow':
                from openai import OpenAI

                config = (
                    ModelConfig.objects.filter(provider="siliconflow")
                    .order_by("-is_active", "-updated_at", "-id")
                    .first()
                )
                if config:
                    base_url = config.api_url
                    api_key = config.api_key
                    model_name = model_name_override or config.model_name
                    max_tokens = config.max_tokens
                    top_p = config.top_p
                    presence_penalty = config.presence_penalty
                    frequency_penalty = config.frequency_penalty
                    extra_headers = config.extra_headers or None
                    extra_body = config.extra_params or None
                    used_model_display_name = config.name or used_model_display_name
                else:
                    base_url = settings.SILICONFLOW_API_URL
                    api_key = settings.SILICONFLOW_API_KEY
                    model_name = model_name_override or settings.SILICONFLOW_MODEL_NAME
                    max_tokens = 4096
                    top_p = 0.7
                    presence_penalty = 0.0
                    frequency_penalty = 0.5
                    extra_headers = None
                    extra_body = {
                        "enable_thinking": False,
                        "thinking_budget": 4096,
                        "min_p": 0.05,
                        "top_k": 50,
                        "response_format": {"type": "text"},
                    }
                    used_model_display_name = "siliconflow"
                used_model_id = model_name

                client = OpenAI(base_url=base_url, api_key=api_key)
                response = client.chat.completions.create(
                    model=model_name,
                    messages=[
                        {"role": "system", "content": rag_system_prompt},
                        {"role": "user", "content": rag_prompt},
                    ],
                    max_tokens=max_tokens,
                    temperature=0.2,
                    top_p=top_p,
                    presence_penalty=presence_penalty,
                    frequency_penalty=frequency_penalty,
                    extra_headers=extra_headers,
                    extra_body=extra_body,
                )
                reply = response.choices[0].message.content
                # 提取 token 使用量
                if hasattr(response, 'usage') and response.usage:
                    input_tokens = response.usage.prompt_tokens or 0
                    output_tokens = response.usage.completion_tokens or 0
                    logger.info(f"RAG Token使用 (siliconflow): input={input_tokens}, output={output_tokens}")
            elif provider == 'deepseek':
                from openai import OpenAI

                config = (
                    ModelConfig.objects.filter(provider="deepseek")
                    .order_by("-is_active", "-updated_at", "-id")
                    .first()
                )
                if config:
                    base_url = config.api_url
                    api_key = config.api_key
                    model_name = model_name_override or config.model_name
                    max_tokens = config.max_tokens
                    top_p = config.top_p
                    presence_penalty = config.presence_penalty
                    frequency_penalty = config.frequency_penalty
                    extra_headers = config.extra_headers or None
                    extra_body = config.extra_params or None
                    used_model_display_name = config.name or used_model_display_name
                else:
                    base_url = settings.DEEPSEEK_R1_API_URL
                    api_key = settings.DEEPSEEK_R1_API_KEY
                    model_name = model_name_override or settings.DEEPSEEK_R1_MODEL_NAME
                    max_tokens = 4096
                    top_p = 0.7
                    presence_penalty = 0.0
                    frequency_penalty = 0.5
                    extra_headers = None
                    extra_body = {
                        "enable_thinking": False,
                        "thinking_budget": 4096,
                        "min_p": 0.05,
                        "top_k": 50,
                        "response_format": {"type": "text"},
                    }
                    used_model_display_name = "deepseek"
                used_model_id = model_name

                client = OpenAI(base_url=base_url, api_key=api_key)
                response = client.chat.completions.create(
                    model=model_name,
                    messages=[
                        {"role": "system", "content": rag_system_prompt},
                        {"role": "user", "content": rag_prompt},
                    ],
                    max_tokens=max_tokens,
                    temperature=0.2,
                    top_p=top_p,
                    presence_penalty=presence_penalty,
                    frequency_penalty=frequency_penalty,
                    extra_headers=extra_headers,
                    extra_body=extra_body,
                )
                reply = response.choices[0].message.content
                # 提取 token 使用量
                if hasattr(response, 'usage') and response.usage:
                    input_tokens = response.usage.prompt_tokens or 0
                    output_tokens = response.usage.completion_tokens or 0
                    logger.info(f"RAG Token使用 (deepseek): input={input_tokens}, output={output_tokens}")
            else:
                # 使用智谱或其他配置的模型
                model_config = self.get_active_model_config(provider=provider)
                from openai import OpenAI
                client = OpenAI(
                    base_url=model_config['api_url'],
                    api_key=model_config['api_key']
                )
                used_model_id = model_name_override or model_config['model_name']
                used_model_display_name = model_config.get('name') or used_model_id

                response = client.chat.completions.create(
                    model=used_model_id,
                    messages=[
                        {"role": "system", "content": rag_system_prompt},
                        {"role": "user", "content": rag_prompt}
                    ],
                    max_tokens=model_config['max_tokens'],
                    temperature=0.2,
                    top_p=model_config.get('top_p', 1.0),
                    presence_penalty=model_config.get('presence_penalty', 0.0),
                    frequency_penalty=model_config.get('frequency_penalty', 0.0),
                    extra_headers=(model_config.get('extra_headers') or None),
                    extra_body=(model_config.get('extra_params') or None),
                )
                reply = response.choices[0].message.content
                # 提取 token 使用量
                if hasattr(response, 'usage') and response.usage:
                    input_tokens = response.usage.prompt_tokens or 0
                    output_tokens = response.usage.completion_tokens or 0
                    logger.info(f"RAG Token使用 ({provider}): input={input_tokens}, output={output_tokens}")

            # 添加来源信息
            if all_sources:
                sources_text = "\n\n📚 参考来源：\n"
                seen_docs = set()
                for source in all_sources[:3]:
                    doc_name = source['document']
                    if doc_name not in seen_docs:
                        sources_text += f"• {doc_name} (相似度: {source['score']*100:.1f}%)\n"
                        seen_docs.add(doc_name)
                reply += sources_text

            logger.info(f"✓ RAG对话成功，使用了 {len(all_contexts)} 条上下文")
            return reply, input_tokens, output_tokens, used_model_id, used_model_display_name
            
        except Exception as e:
            logger.error(f"RAG对话失败: {str(e)}", exc_info=True)
            return (
                f"⚠️ 知识库查询失败: {str(e)}\n\n请尝试取消选择知识库进行普通对话。",
                0,
                0,
                used_model_id,
                used_model_display_name,
            )
    
    def call_xfyun_spark(self, message):
        """调用讯飞星火模型 - 使用 WebSocket 方式

        Returns:
            tuple: (回复文本, input_tokens, output_tokens) 或仅回复文本（向后兼容）
        """
        try:
            import websocket
            import json
            import hmac
            import hashlib
            import base64
            from datetime import datetime
            from time import mktime
            from wsgiref.handlers import format_date_time
            from urllib.parse import urlparse, urlencode
            import ssl
            import threading
        except ImportError as e:
            logger.error(f"导入讯飞星火依赖失败: {str(e)}")
            return "⚠️ 系统配置错误，请安装 websocket-client 库: pip install websocket-client", 0, 0

        # 讯飞星火配置
        appid = settings.XFYUN_APPID
        api_key = settings.XFYUN_API_KEY
        api_secret = settings.XFYUN_API_SECRET

        # 配置验证
        if not all([appid, api_key, api_secret]):
            logger.warning("讯飞星火配置不完整")
            return "⚠️ 讯飞星火未配置，请在.env文件中配置XFYUN_APPID、XFYUN_API_KEY和XFYUN_API_SECRET", 0, 0

        # Spark X1.5 深度推理版本 WebSocket API
        spark_url = "wss://spark-api.xf-yun.com/v1/x1"

        logger.info(f"开始调用讯飞星火 X1.5, 消息长度: {len(message)}, APPID: {appid}")
        
        # 生成鉴权 URL
        def create_url():
            url_parsed = urlparse(spark_url)
            host = url_parsed.netloc
            path = url_parsed.path
            
            # 生成 RFC1123 格式的时间戳
            now = datetime.now()
            date = format_date_time(mktime(now.timetuple()))
            
            # 拼接签名原文
            signature_origin = f"host: {host}\ndate: {date}\nGET {path} HTTP/1.1"
            
            # 使用 hmac-sha256 进行加密
            signature_sha = hmac.new(
                api_secret.encode('utf-8'),
                signature_origin.encode('utf-8'),
                digestmod=hashlib.sha256
            ).digest()
            signature_sha_base64 = base64.b64encode(signature_sha).decode('utf-8')
            
            # 构建鉴权参数
            authorization_origin = f'api_key="{api_key}", algorithm="hmac-sha256", headers="host date request-line", signature="{signature_sha_base64}"'
            authorization = base64.b64encode(authorization_origin.encode('utf-8')).decode('utf-8')
            
            # 构建完整 URL
            params = {
                "authorization": authorization,
                "date": date,
                "host": host
            }
            
            return spark_url + '?' + urlencode(params)
        
        # 构建系统提示（包含思维链指示）
        system_prompt = """你是讯飞星火认知大模型，一个专业的AI助手。

【重要】回答格式要求：
- 在回答问题之前，请先在 <think></think> 标签内展示你的思考过程
- 思考过程应包括：问题分析、关键点梳理、解决思路
- 思考完成后，在标签外给出最终的简洁答案

示例格式：
<think>
让我分析一下这个问题...
1. 首先...
2. 其次...
3. 因此...
</think>

这是我的最终答案..."""

        # 构建请求数据 - X1.5 使用 spark-x domain
        data = {
            "header": {
                "app_id": appid,
                "uid": "user123"
            },
            "parameter": {
                "chat": {
                    "domain": "spark-x",  # X1.5 深度推理版本使用 spark-x
                    "temperature": 0.5,
                    "max_tokens": 4096
                }
            },
            "payload": {
                "message": {
                    "text": [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": message}
                    ]
                }
            }
        }
        
        # 存储响应
        response_text = []
        error_msg = None
        ws_finished = threading.Event()
        token_usage = {'input_tokens': 0, 'output_tokens': 0}  # Token 使用量

        def on_message(ws, message_data):
            nonlocal error_msg, token_usage
            try:
                result = json.loads(message_data)
                logger.debug(f"讯飞星火响应: {json.dumps(result, ensure_ascii=False)[:200]}")

                code = result['header']['code']
                if code != 0:
                    error_msg = f"错误码: {code}, 消息: {result['header'].get('message', '未知错误')}"
                    logger.error(f'讯飞星火错误: {error_msg}')
                    ws.close()
                    ws_finished.set()
                else:
                    choices = result.get("payload", {}).get("choices", {})
                    status = choices.get("status", 0)
                    text_list = choices.get("text", [])

                    for text_item in text_list:
                        if "content" in text_item:
                            response_text.append(text_item["content"])

                    # 提取 token 使用量（讯飞星火可能在最后一帧返回 usage）
                    if status == 2:  # 最后一帧
                        usage_data = result.get("payload", {}).get("usage", {})
                        if usage_data:
                            token_usage['input_tokens'] = usage_data.get('text', {}).get('question_tokens', 0)
                            token_usage['output_tokens'] = usage_data.get('text', {}).get('answer_tokens', 0)
                            logger.info(f"讯飞星火 Token 使用: input={token_usage['input_tokens']}, output={token_usage['output_tokens']}")
                        ws.close()
                        ws_finished.set()
            except Exception as e:
                error_msg = f"解析响应失败: {str(e)}"
                logger.error(f"讯飞星火解析错误: {error_msg}", exc_info=True)
                ws.close()
                ws_finished.set()
        
        def on_error(ws, error):
            nonlocal error_msg
            error_msg = f"WebSocket 错误: {str(error)}"
            logger.error(f"讯飞星火 WebSocket 错误: {error}")
            ws_finished.set()
        
        def on_close(ws, close_status_code, close_msg):
            logger.debug(f"讯飞星火连接关闭: {close_status_code}, {close_msg}")
            ws_finished.set()
        
        def on_open(ws):
            try:
                ws.send(json.dumps(data))
                logger.debug("讯飞星火请求已发送")
            except Exception as e:
                logger.error(f"发送请求失败: {str(e)}")
                ws_finished.set()
        
        try:
            # 创建 WebSocket 连接
            ws_url = create_url()
            
            ws = websocket.WebSocketApp(
                ws_url,
                on_message=on_message,
                on_error=on_error,
                on_close=on_close,
                on_open=on_open
            )
            
            # 在新线程中运行
            wst = threading.Thread(target=lambda: ws.run_forever(sslopt={"cert_reqs": ssl.CERT_NONE}))
            wst.daemon = True
            wst.start()
            
            # 等待完成，最多 30 秒
            ws_finished.wait(timeout=30)

            if error_msg:
                logger.warning(f"讯飞星火调用失败: {error_msg}")
                return f"⚠️ 讯飞星火调用失败: {error_msg}", 0, 0

            if response_text:
                result = ''.join(response_text)
                logger.info(f"讯飞星火调用成功, 响应长度: {len(result)}")
                return result, token_usage['input_tokens'], token_usage['output_tokens']
            else:
                logger.warning("讯飞星火未返回内容或超时")
                return "⚠️ 讯飞星火未返回内容或请求超时", 0, 0

        except Exception as e:
            logger.error(f"讯飞星火调用异常: {str(e)}", exc_info=True)
            return f"⚠️ 讯飞星火调用异常: {str(e)}", 0, 0

        except requests.exceptions.Timeout:
            logger.error("讯飞星火请求超时")
            return "⚠️ 讯飞星火请求超时（30秒），请检查网络或切换到智谱 GLM-4 模型。", 0, 0

        except requests.exceptions.HTTPError as e:
            error_detail = ""
            try:
                error_detail = e.response.json()
            except:
                error_detail = e.response.text
            logger.error(f"讯飞星火 HTTP 错误: {e.response.status_code} - {error_detail}")
            return f"⚠️ 讯飞星火调用失败: HTTP {e.response.status_code}\n详情: {error_detail}\n\n建议切换到智谱 GLM-4 模型。", 0, 0

        except requests.exceptions.RequestException as e:
            logger.error(f"讯飞星火网络错误: {str(e)}")
            return f"⚠️ 讯飞星火网络错误: {str(e)}\n\n建议切换到智谱 GLM-4 模型。", 0, 0

        except KeyError as e:
            logger.error(f"讯飞星火响应格式错误: {str(e)}")
            return f"⚠️ 讯飞星火响应格式错误: {str(e)}\n\n建议切换到智谱 GLM-4 模型。", 0, 0

        except Exception as e:
            logger.error(f"讯飞星火调用异常: {str(e)}", exc_info=True)
            return f"⚠️ 讯飞星火调用异常: {str(e)}\n\n建议切换到智谱 GLM-4 模型。", 0, 0
    
    def post(self, request):
        """处理聊天消息"""
        serializer = ChatMessageSerializer(data=request.data)
        if not serializer.is_valid():
            logger.warning(f"聊天消息验证失败: {serializer.errors}")
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
        
        message = serializer.validated_data.get('message', '').strip()
        has_file = serializer.validated_data.get('hasFile', False)
        nickname = (request.data.get('nickname') or '').strip()
        region = (serializer.validated_data.get('region') or '').strip()
        selected_model = request.data.get('model', 'zhipu')  # 获取选择的模型（ModelCatalog.model_id）
        selected_model, selected_provider, model_name_override, _catalog = resolve_model_selection(selected_model)
        knowledge_base_ids = request.data.get('knowledge_base_ids', [])  # 获取选中的知识库ID列表
        deep_think = request.data.get('deep_think', False)  # 是否开启深度思考
        kb_qa_enabled = request.data.get('kb_qa_enabled', True)
        rag_top_k = request.data.get('rag_top_k', 5)
        rag_max_chunks = request.data.get('rag_max_chunks', 8)
        use_hybrid = request.data.get('use_hybrid', True)
        api_config_id = request.data.get('api_config_id')  # 自定义 API 配置 ID

        if not self._is_model_visible(selected_model):
            return Response(
                {"error": "该模型已被超级管理员关闭，暂不可用"},
                status=status.HTTP_403_FORBIDDEN,
            )

        # 验证用户是否有权限使用该模型
        if request.user.is_authenticated and request.user.username != getattr(settings, 'SUPER_ADMIN_USERNAME', 'caihd'):
            has_permission = UserModelAllocation.objects.filter(
                user=request.user,
                model_id=str(selected_model).strip()
            ).exists()

            if not has_permission:
                logger.warning(f"用户 {request.user.username} 尝试使用未分配的模型: {selected_model}")
                return Response(
                    {"error": "您没有权限使用此模型，请联系管理员分配"},
                    status=status.HTTP_403_FORBIDDEN,
                )

        # 如果消息为空，返回提示
        if not message:
            return Response(
                {'reply': '请输入您的问题，或者上传文档后使用"处理文档"或"AI分析"功能。'},
                status=status.HTTP_200_OK
            )
        
        logger.info(f"收到聊天消息, 模型: {selected_model}, 消息长度: {len(message)}, 知识库IDs: {knowledge_base_ids}, api_config_id: {api_config_id}")

        # Token 使用量统计
        input_tokens = 0
        output_tokens = 0
        used_model_id = str(selected_model or "").strip() or "unknown"
        used_model_display_name = None

        try:
            # 如果选择了知识库且启用知识库问答，使用RAG模式
            if kb_qa_enabled and knowledge_base_ids and len(knowledge_base_ids) > 0:
                logger.info(f"✓ 使用RAG模式，知识库数量: {len(knowledge_base_ids)}")
                try:
                    rag_top_k_int = max(1, min(int(rag_top_k), 20))
                except Exception:
                    rag_top_k_int = 5
                try:
                    rag_max_chunks_int = max(1, min(int(rag_max_chunks), 20))
                except Exception:
                    rag_max_chunks_int = 8

                reply, input_tokens, output_tokens, used_model_id, used_model_display_name = self._rag_chat(
                    message,
                    knowledge_base_ids,
                    selected_model,
                    rag_top_k=rag_top_k_int,
                    rag_max_chunks=rag_max_chunks_int,
                    use_hybrid=bool(use_hybrid)
                )
            # 使用自定义 API 配置
            # 支持两种模式：
            # 1. selected_model == 'custom' 且提供 api_config_id（旧模式）
            # 2. selected_model 以 'custom_' 开头，格式为 custom_{provider}_{config_id}（新模式）
            elif (selected_model == 'custom' and api_config_id) or (str(selected_model).startswith('custom_')):
                # 从模型 ID 中提取 api_config_id
                if api_config_id:
                    # 使用显式传递的 api_config_id
                    config_id = api_config_id
                elif str(selected_model).startswith('custom_'):
                    # 从模型 ID 中提取：custom_{provider}_{config_id}
                    parts = str(selected_model).split('_')
                    if len(parts) >= 3:
                        try:
                            config_id = int(parts[-1])  # 最后一部分是 config_id
                        except (ValueError, IndexError):
                            logger.error(f"无法从模型 ID 中提取 config_id: {selected_model}")
                            reply = "⚠️ 模型配置 ID 格式错误。"
                            config_id = None
                    else:
                        logger.error(f"模型 ID 格式不正确: {selected_model}")
                        reply = "⚠️ 模型 ID 格式不正确。"
                        config_id = None
                else:
                    config_id = None

                if config_id:
                    logger.info(f"使用自定义 API 配置, ID: {config_id}")
                    try:
                        config = ModelConfig.objects.get(id=config_id)
                        from openai import OpenAI
                        client = OpenAI(
                            base_url=config.api_url,
                            api_key=config.api_key
                        )

                        # 构建系统提示
                        system_prompt = """你是一个专业的AI助手，可以帮助用户：
1. 解答各种问题
2. 提供专业的建议和分析
3. 进行友好、专业的对话

请用简洁、友好的方式回答用户的问题。"""

                        if has_file:
                            system_prompt += "\n\n注意：用户已上传文档，可以引导用户使用'处理文档'或'AI分析'功能。"

                        response = client.chat.completions.create(
                            model=config.model_name,
                            messages=[
                                {"role": "system", "content": system_prompt},
                                {"role": "user", "content": message}
                            ],
                            max_tokens=config.max_tokens,
                            temperature=config.temperature,
                            top_p=config.top_p,
                            presence_penalty=config.presence_penalty,
                            frequency_penalty=config.frequency_penalty,
                            extra_headers=(config.extra_headers or None),
                            extra_body=(config.extra_params or None),
                        )

                        reply = response.choices[0].message.content
                        # 提取 token 使用量
                        if hasattr(response, 'usage') and response.usage:
                            input_tokens = response.usage.prompt_tokens or 0
                            output_tokens = response.usage.completion_tokens or 0
                            logger.info(f"Token使用 (custom): input={input_tokens}, output={output_tokens}")
                        used_model_id = config.model_name
                        used_model_display_name = config.name or config.model_name
                    except ModelConfig.DoesNotExist:
                        logger.error(f"自定义 API 配置不存在: {config_id}")
                        reply = "⚠️ 自定义 API 配置不存在，请重新配置。"
                    except Exception as e:
                        logger.error(f"自定义 API 调用失败: {str(e)}", exc_info=True)
                        reply = f"⚠️ 自定义 API 调用失败: {str(e)}"
            # 根据选择的模型调用不同的API
            elif selected_provider == 'xfyun':
                # 使用讯飞星火模型（支持 token 统计）
                logger.info("使用讯飞星火模型")
                # 尝试从模型配置中获取 model_name，否则使用 model_name_override 或默认值
                xfyun_config = ModelConfig.objects.filter(provider="xfyun").order_by("-is_active", "-updated_at", "-id").first()
                if xfyun_config:
                    used_model_id = model_name_override or xfyun_config.model_name
                    used_model_display_name = xfyun_config.name or "讯飞星火"
                else:
                    used_model_id = model_name_override or "spark"
                    used_model_display_name = "讯飞星火"
                xfyun_result = self.call_xfyun_spark(message)
                # 兼容返回值：可能是元组 (reply, input_tokens, output_tokens) 或仅 reply
                if isinstance(xfyun_result, tuple):
                    reply, input_tokens, output_tokens = xfyun_result
                    logger.info(f"Token使用 (xfyun): input={input_tokens}, output={output_tokens}")
                else:
                    reply = xfyun_result
            elif selected_provider == 'moonshot':
                # 使用 Moonshot AI 模型
                logger.info("使用 Moonshot AI 模型")
                from openai import OpenAI
                # 尝试从模型配置中获取配置，否则使用环境变量
                moonshot_config = ModelConfig.objects.filter(provider="moonshot").order_by("-is_active", "-updated_at", "-id").first()
                if moonshot_config:
                    base_url = moonshot_config.api_url
                    api_key = moonshot_config.api_key
                    used_model_id = model_name_override or moonshot_config.model_name
                    used_model_display_name = moonshot_config.name or used_model_id
                else:
                    base_url = settings.MOONSHOT_API_URL.replace('/chat/completions', '')
                    api_key = settings.MOONSHOT_API_KEY
                    used_model_id = model_name_override or settings.MOONSHOT_MODEL_NAME
                    used_model_display_name = used_model_id

                client = OpenAI(base_url=base_url, api_key=api_key)

                # 构建系统提示
                system_prompt = """你是 Kimi，由 Moonshot AI 提供的人工智能助手，你更擅长中文和英文的对话。你会为用户提供安全，有帮助，准确的回答。同时，你会拒绝一切涉及恐怖主义，种族歧视，黄色暴力等问题的回答。Moonshot AI 为专有名词，不可翻译成其他语言。

请用简洁、友好的方式回答用户的问题。"""

                # 根据是否有文件调整提示
                if has_file:
                    system_prompt += "\n\n注意：用户已上传文档，可以引导用户使用'处理文档'或'AI分析'功能。"

                # 调用大语言模型
                response = client.chat.completions.create(
                    model=used_model_id,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": message}
                    ],
                    max_tokens=2000,
                    temperature=0.7
                )

                reply = response.choices[0].message.content
                # 提取 token 使用量
                if hasattr(response, 'usage') and response.usage:
                    input_tokens = response.usage.prompt_tokens or 0
                    output_tokens = response.usage.completion_tokens or 0
                    logger.info(f"Token使用 (moonshot): input={input_tokens}, output={output_tokens}")
            elif selected_provider == 'openrouter':
                # 使用 OpenRouter 模型
                logger.info("使用 OpenRouter GPT-4o 模型")
                from openai import OpenAI

                # 构建额外的 headers
                extra_headers = {}
                if settings.OPENROUTER_SITE_URL:
                    extra_headers["HTTP-Referer"] = settings.OPENROUTER_SITE_URL
                if settings.OPENROUTER_SITE_NAME:
                    extra_headers["X-Title"] = settings.OPENROUTER_SITE_NAME

                client = OpenAI(
                    base_url=settings.OPENROUTER_API_URL,
                    api_key=settings.OPENROUTER_API_KEY
                )

                # 构建系统提示
                system_prompt = """你是一个专业的AI助手，可以帮助用户：
1. 解答各种问题
2. 提供专业的建议和分析
3. 进行友好、专业的对话

请用简洁、友好的方式回答用户的问题。"""

                # 根据是否有文件调整提示
                if has_file:
                    system_prompt += "\n\n注意：用户已上传文档，可以引导用户使用'处理文档'或'AI分析'功能。"

                # 调用大语言模型
                response = client.chat.completions.create(
                    model=model_name_override or settings.OPENROUTER_MODEL_NAME,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": message}
                    ],
                    max_tokens=4000,
                    temperature=0.7,
                    extra_headers=extra_headers if extra_headers else None
                )

                reply = response.choices[0].message.content
                # 提取 token 使用量
                if hasattr(response, 'usage') and response.usage:
                    input_tokens = response.usage.prompt_tokens or 0
                    output_tokens = response.usage.completion_tokens or 0
                    logger.info(f"Token使用 (openrouter): input={input_tokens}, output={output_tokens}")
                used_model_id = model_name_override or settings.OPENROUTER_MODEL_NAME
                used_model_display_name = used_model_id
            elif selected_provider == 'siliconflow':
                logger.info("使用 SiliconFlow 模型")
                from openai import OpenAI

                config = (
                    ModelConfig.objects.filter(provider="siliconflow")
                    .order_by("-is_active", "-updated_at", "-id")
                    .first()
                )
                if config:
                    base_url = config.api_url
                    api_key = config.api_key
                    model_name = model_name_override or config.model_name
                    max_tokens = config.max_tokens
                    temperature = config.temperature
                    top_p = config.top_p
                    presence_penalty = config.presence_penalty
                    frequency_penalty = config.frequency_penalty
                    extra_headers = config.extra_headers or None
                    extra_body = config.extra_params or None
                else:
                    base_url = settings.SILICONFLOW_API_URL
                    api_key = settings.SILICONFLOW_API_KEY
                    model_name = model_name_override or settings.SILICONFLOW_MODEL_NAME
                    max_tokens = 4096
                    temperature = 0.7
                    top_p = 0.7
                    presence_penalty = 0.0
                    frequency_penalty = 0.5
                    extra_headers = None
                    extra_body = {
                        "enable_thinking": False,
                        "thinking_budget": 4096,
                        "min_p": 0.05,
                        "top_k": 50,
                        "response_format": {"type": "text"},
                    }

                client = OpenAI(base_url=base_url, api_key=api_key)

                system_prompt = """你是一个专业的AI助手，可以帮助用户：
1. 解答各种问题
2. 提供专业的建议和分析
3. 进行友好、专业的对话

请用简洁、友好的方式回答用户的问题。"""

                if has_file:
                    system_prompt += "\n\n注意：用户已上传文档，可以引导用户使用'处理文档'或'AI分析'功能。"

                response = client.chat.completions.create(
                    model=model_name,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": message},
                    ],
                    max_tokens=max_tokens,
                    temperature=temperature,
                    top_p=top_p,
                    presence_penalty=presence_penalty,
                    frequency_penalty=frequency_penalty,
                    extra_headers=extra_headers,
                    extra_body=extra_body,
                )
                reply = response.choices[0].message.content
                # 提取 token 使用量
                if hasattr(response, 'usage') and response.usage:
                    input_tokens = response.usage.prompt_tokens or 0
                    output_tokens = response.usage.completion_tokens or 0
                    logger.info(f"Token使用 (siliconflow): input={input_tokens}, output={output_tokens}")
                used_model_id = model_name
                used_model_display_name = (config.name if config else None) or used_model_id
            elif selected_provider == 'deepseek':
                # 使用 DeepSeek R1 模型
                logger.info("使用 DeepSeek R1 模型")
                from openai import OpenAI

                config = (
                    ModelConfig.objects.filter(provider="deepseek")
                    .order_by("-is_active", "-updated_at", "-id")
                    .first()
                )
                if config:
                    base_url = config.api_url
                    api_key = config.api_key
                    model_name = model_name_override or config.model_name
                    max_tokens = config.max_tokens
                    temperature = config.temperature
                    top_p = config.top_p
                    presence_penalty = config.presence_penalty
                    frequency_penalty = config.frequency_penalty
                    extra_headers = config.extra_headers or None
                    extra_body = config.extra_params or None
                else:
                    base_url = settings.DEEPSEEK_R1_API_URL
                    api_key = settings.DEEPSEEK_R1_API_KEY
                    model_name = model_name_override or settings.DEEPSEEK_R1_MODEL_NAME
                    max_tokens = 4096
                    temperature = 0.7
                    top_p = 0.7
                    presence_penalty = 0.0
                    frequency_penalty = 0.5
                    extra_headers = None
                    extra_body = {
                        "enable_thinking": False,
                        "thinking_budget": 4096,
                        "min_p": 0.05,
                        "top_k": 50,
                        "response_format": {"type": "text"},
                    }

                client = OpenAI(base_url=base_url, api_key=api_key)

                system_prompt = """你是一个专业的AI助手，可以帮助用户：
1. 解答各种问题
2. 提供专业的建议和分析
3. 进行友好、专业的对话

请用简洁、友好的方式回答用户的问题。"""

                if has_file:
                    system_prompt += "\n\n注意：用户已上传文档，可以引导用户使用'处理文档'或'AI分析'功能。"

                response = client.chat.completions.create(
                    model=model_name,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": message},
                    ],
                    max_tokens=max_tokens,
                    temperature=temperature,
                    top_p=top_p,
                    presence_penalty=presence_penalty,
                    frequency_penalty=frequency_penalty,
                    extra_headers=extra_headers,
                    extra_body=extra_body,
                )
                reply = response.choices[0].message.content
                # 提取 token 使用量
                if hasattr(response, 'usage') and response.usage:
                    input_tokens = response.usage.prompt_tokens or 0
                    output_tokens = response.usage.completion_tokens or 0
                    logger.info(f"Token使用 (deepseek): input={input_tokens}, output={output_tokens}")
                used_model_id = model_name
                used_model_display_name = (config.name if config else None) or used_model_id
            else:
                # 使用 OpenAI 兼容接口（含智谱/自定义厂商）；若未配置则回退默认
                logger.info(f"使用 {selected_provider} 模型")
                from openai import OpenAI

                config = (
                    ModelConfig.objects.filter(provider=str(selected_provider).strip())
                    .order_by("-is_active", "-updated_at", "-id")
                    .first()
                )
                if config:
                    base_url = config.api_url
                    api_key = config.api_key
                    model_name = model_name_override or config.model_name
                    max_tokens = config.max_tokens
                    temperature = config.temperature
                    top_p = config.top_p
                    presence_penalty = config.presence_penalty
                    frequency_penalty = config.frequency_penalty
                    extra_headers = config.extra_headers or None
                    extra_body = config.extra_params or None
                else:
                    base_url = settings.SF_DEEPSEEK_API_URL
                    api_key = settings.SF_DEEPSEEK_API_KEY
                    model_name = model_name_override or settings.SF_MODEL_NAME
                    max_tokens = 2000
                    temperature = 0.7
                    top_p = 1.0
                    presence_penalty = 0.0
                    frequency_penalty = 0.0
                    extra_headers = None
                    extra_body = None

                client = OpenAI(base_url=base_url, api_key=api_key)
                
                # 构建系统提示
                system_prompt = """你是一个专业的AI助手，可以帮助用户：
1. 解答各种问题
2. 提供专业的建议和分析
3. 进行友好、专业的对话

请用简洁、友好的方式回答用户的问题。"""
                
                # 根据是否有文件调整提示
                if has_file:
                    system_prompt += "\n\n注意：用户已上传文档，可以引导用户使用'处理文档'或'AI分析'功能。"
                
                # 调用大语言模型
                response = client.chat.completions.create(
                    model=model_name,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": message}
                    ],
                    max_tokens=max_tokens,
                    temperature=temperature,
                    top_p=top_p,
                    presence_penalty=presence_penalty,
                    frequency_penalty=frequency_penalty,
                    extra_headers=extra_headers,
                    extra_body=extra_body,
                )

                reply = response.choices[0].message.content
                # 提取 token 使用量
                if hasattr(response, 'usage') and response.usage:
                    input_tokens = response.usage.prompt_tokens or 0
                    output_tokens = response.usage.completion_tokens or 0
                    logger.info(f"Token使用 ({selected_provider}): input={input_tokens}, output={output_tokens}")
                used_model_id = model_name
                used_model_display_name = (config.name if config else None) or used_model_id

            logger.info(f"聊天响应成功, 回复长度: {len(reply)}")

            if (not nickname or nickname == "匿名") and getattr(request.user, "is_authenticated", False):
                nickname = getattr(request.user, "username", "") or "匿名"

            payload_user_id = request.data.get("user_id") or request.data.get("userId")

            log_inquiry(
                user=request.user,
                user_id=getattr(request.user, "user_id", None) or payload_user_id,
                nickname=nickname or "匿名",
                region=region or "",
                question=message,
                answer=reply,
                model_id=used_model_id,
                model_display_name=used_model_display_name,
                knowledge_base_ids=knowledge_base_ids,
                has_file=has_file,
                deep_think=deep_think,
                is_public=True,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
            )
            
            result_serializer = ChatResponseSerializer(data={'reply': reply})
            if result_serializer.is_valid():
                return Response(result_serializer.data, status=status.HTTP_200_OK)
            return Response(result_serializer.errors, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
            
        except ImportError as e:
            logger.error(f"导入OpenAI库失败: {str(e)}")
            return Response(
                {'error': '系统配置错误，请联系管理员'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
        except Exception as e:
            logger.error(f"对话处理失败: {str(e)}", exc_info=True)
            return Response(
                {'error': f'对话处理出错: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )



class KnowledgeBaseViewSet(viewsets.ModelViewSet):
    """知识库视图集"""
    queryset = KnowledgeBase.objects.all()
    serializer_class = KnowledgeBaseSerializer
    permission_classes = [AllowAny]

    def get_queryset(self):
        return (
            super()
            .get_queryset()
            .annotate(
                document_count=Count("documents", distinct=True),
                document_total_size=Coalesce(Sum("documents__file_size"), 0),
            )
        )
    
    def perform_create(self, serializer):
        """创建知识库"""
        instance = serializer.save()

    def destroy(self, request, *args, **kwargs):
        """删除知识库（同时清理向量集合与 BM25 索引）"""
        kb = self.get_object()
        collection_name = f"kb_{kb.id}"
        try:
            vector_service = VectorDatabaseService()
            vector_service.delete_collection(collection_name)
        except Exception as e:
            logger.warning(f"删除向量集合失败: {str(e)}")
        try:
            from .bm25_index import delete_bm25_index
            delete_bm25_index(collection_name)
        except Exception as e:
            logger.warning(f"删除 BM25 索引失败: {str(e)}")
        return super().destroy(request, *args, **kwargs)
    
    @action(detail=True, methods=['post'])
    def upload_document(self, request, pk=None):
        """上传文档到知识库（同时添加到向量数据库和GitHub）"""
        knowledge_base = self.get_object()
        
        if 'file' not in request.FILES:
            return Response({'error': '请上传文件'}, status=status.HTTP_400_BAD_REQUEST)
        
        uploaded_file = request.FILES['file']
        
        logger.info(f"开始上传文档: {uploaded_file.name}, 大小: {uploaded_file.size} bytes, 知识库: {knowledge_base.name}")
        
        # 创建文档记录
        document = Document.objects.create(
            knowledge_base=knowledge_base,
            name=uploaded_file.name,
            file=uploaded_file,
            file_size=uploaded_file.size,
            status='processing'
        )
        
        try:
            # 提取文档内容
            if uploaded_file.name.endswith('.docx'):
                logger.info(f"正在提取文档内容: {document.id}")
                doc = docx.Document(uploaded_file)
                content = '\n'.join([para.text for para in doc.paragraphs])
                document.content = content
                document.status = 'completed'
                document.save()
                logger.info(f"文档内容提取完成: {document.id}, 内容长度: {len(content)}")
                
                # 添加到向量数据库
                try:
                    logger.info(f"开始向量化处理: {document.id}")
                    vector_service = VectorDatabaseService()
                    collection_name = f"kb_{knowledge_base.id}"
                    file_path = document.file.path
                    
                    metadata = {
                        'filename': document.name,
                        'knowledge_base_id': str(knowledge_base.id),
                        'document_id': str(document.id)
                    }
                    
                    success = vector_service.add_document(
                        collection_name,
                        str(document.id),
                        file_path,
                        metadata
                    )
                    
                    if success:
                        logger.info(f"✓ 文档已成功添加到向量数据库: {document.id}")
                    else:
                        logger.warning(f"⚠ 文档添加到向量数据库失败，但文档已保存: {document.id}")
                        
                except Exception as ve:
                    logger.error(f"✗ 添加到向量数据库失败: {str(ve)}", exc_info=True)
                    # 不影响主流程，继续返回成功
            else:
                document.status = 'failed'
                document.save()
                logger.warning(f"不支持的文件格式: {uploaded_file.name}")
                return Response({'error': '仅支持.docx格式'}, status=status.HTTP_400_BAD_REQUEST)
            
            serializer = DocumentSerializer(document)
            logger.info(f"✓ 文档上传完成: {document.id}")
            return Response(serializer.data, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            document.status = 'failed'
            document.save()
            logger.error(f"✗ 文档上传失败: {str(e)}", exc_info=True)
            return Response({'error': str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
    
    @action(detail=True, methods=['get'])
    def documents(self, request, pk=None):
        """获取知识库的所有文档"""
        knowledge_base = self.get_object()
        documents = knowledge_base.documents.all()
        serializer = DocumentSerializer(documents, many=True)
        return Response(serializer.data)
    
    @action(detail=True, methods=['post'])
    def search(self, request, pk=None):
        """在知识库中搜索（支持混合检索）"""
        knowledge_base = self.get_object()
        query = request.data.get('query', '')
        use_vector = request.data.get('use_vector', True)
        use_hybrid = request.data.get('use_hybrid', True)
        top_k = request.data.get('top_k', 5)
        
        if not query:
            return Response({'error': '请提供搜索关键词'}, status=status.HTTP_400_BAD_REQUEST)
        
        # 使用向量搜索
        if use_vector:
            try:
                vector_service = VectorDatabaseService()
                collection_name = f"kb_{knowledge_base.id}"

                if use_hybrid:
                    results = vector_service.hybrid_search(
                        collection_name,
                        query,
                        top_k=top_k,
                        filter_metadata={'knowledge_base_id': str(knowledge_base.id)}
                    )
                    method = 'hybrid_search'
                else:
                    results = vector_service.search(
                        collection_name,
                        query,
                        top_k=top_k,
                        filter_metadata={'knowledge_base_id': str(knowledge_base.id)}
                    )
                    method = 'vector_search'

                return Response({
                    'query': query,
                    'method': method,
                    'results': results,
                    'total': len(results)
                })
            except Exception as e:
                logger.error(f"向量搜索失败: {str(e)}")
                # 降级到关键词搜索
                use_vector = False
        
        # 关键词搜索（降级方案）
        if not use_vector:
            documents = knowledge_base.documents.filter(
                content__icontains=query,
                status='completed'
            )
            
            results = []
            for doc in documents:
                paragraphs = doc.content.split('\n')
                matched_paragraphs = [p for p in paragraphs if query in p]
                
                results.append({
                    'document_id': doc.id,
                    'document_name': doc.name,
                    'matched_content': matched_paragraphs[:3]
                })
            
            return Response({
                'query': query,
                'method': 'keyword_search',
                'results': results,
                'total': len(results)
            })
    
    @action(detail=True, methods=['post'])
    def rag_query(self, request, pk=None):
        """知识库 RAG 查询"""
        knowledge_base = self.get_object()
        query = request.data.get('query', '')
        top_k = request.data.get('top_k', 3)
        
        if not query:
            return Response({'error': '请提供查询内容'}, status=status.HTTP_400_BAD_REQUEST)
        
        try:
            vector_service = VectorDatabaseService()
            collection_name = f"kb_{knowledge_base.id}"
            
            # RAG 查询
            rag_result = vector_service.rag_query(collection_name, query, top_k=top_k)
            
            # 使用 LLM 生成回答
            if rag_result['context'] or knowledge_base.description:
                try:
                    from openai import OpenAI
                    # 连接智谱 GLM-4 API
                    client = OpenAI(
                        base_url=settings.SF_DEEPSEEK_API_URL,  # 智谱 API 端点
                        api_key=settings.SF_DEEPSEEK_API_KEY   # 智谱 API 密钥
                    )
                    
                    # 构建完整上下文，包括知识库描述
                    full_context = f"知识库描述：\n{knowledge_base.description}\n\n"
                    if rag_result['context']:
                        full_context += f"相关文档内容：\n{rag_result['context']}"
                    
                    prompt = f"""基于知识库"{knowledge_base.name}"中的内容回答问题。

问题: {query}

{full_context}

请根据上述内容详细回答问题。如果内容中没有相关信息，请说明。"""
                    
                    response = client.chat.completions.create(
                        model=settings.SF_MODEL_NAME,  # 智谱模型名称，默认为 glm-4
                        messages=[
                            {"role": "system", "content": "你是一个专业的知识库问答助手，请基于提供的文档内容准确回答问题。"},
                            {"role": "user", "content": prompt}
                        ],
                        max_tokens=2000,
                        temperature=0.7,
                        top_p=0.9
                    )
                    
                    rag_result['answer'] = response.choices[0].message.content
                    logger.info(f"RAG 查询成功，已使用智谱 GLM-4 生成回答")
                    
                except Exception as e:
                    logger.error(f"智谱 GLM-4 生成回答失败: {str(e)}")
                    rag_result['answer'] = None
                    rag_result['llm_error'] = str(e)
            
            return Response(rag_result, status=status.HTTP_200_OK)
            
        except Exception as e:
            logger.error(f"RAG 查询失败: {str(e)}", exc_info=True)
            return Response(
                {'error': f'查询失败: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class DocumentViewSet(viewsets.ModelViewSet):
    """文档视图集"""
    queryset = Document.objects.all()
    serializer_class = DocumentSerializer
    permission_classes = [AllowAny]
    
    def destroy(self, request, *args, **kwargs):
        """删除文档（同时从向量数据库删除）"""
        document = self.get_object()
        
        # 从向量数据库删除
        try:
            vector_service = VectorDatabaseService()
            collection_name = f"kb_{document.knowledge_base.id}"
            vector_service.delete_document(collection_name, str(document.id))
            logger.info(f"文档已从向量数据库删除: {document.id}")
        except Exception as e:
            logger.error(f"从向量数据库删除失败: {str(e)}")
        
        # 删除文件
        if document.file:
            document.file.delete()
        
        return super().destroy(request, *args, **kwargs)
    
    @action(detail=True, methods=['get'])
    def download(self, request, pk=None):
        """下载文档"""
        try:
            document = self.get_object()
            
            if not document.file or not document.file.name:
                logger.error(f"文档 {pk} 没有关联文件")
                return Response(
                    {'error': '文档没有关联文件'}, 
                    status=status.HTTP_404_NOT_FOUND
                )
            
            # 检查文件是否存在
            file_path = os.path.join(settings.MEDIA_ROOT, str(document.file))
            if not os.path.exists(file_path):
                logger.error(f"文件不存在: {file_path}")
                return Response(
                    {'error': '文件不存在'}, 
                    status=status.HTTP_404_NOT_FOUND
                )
            
            # 获取文件内容类型
            import mimetypes
            content_type, encoding = mimetypes.guess_type(file_path)
            content_type = content_type or 'application/octet-stream'
            
            # 构建响应
            from django.http import FileResponse
            from django.utils.encoding import escape_uri_path
            response = FileResponse(open(file_path, 'rb'), content_type=content_type)
            filename = os.path.basename(document.file.name)
            response['Content-Disposition'] = f'attachment; filename="{escape_uri_path(filename)}"'
            response['Content-Length'] = os.path.getsize(file_path)
            
            logger.info(f"文档下载成功: {document.id} - {document.name}")
            return response
            
        except FileNotFoundError:
            logger.error(f"文件不存在: {file_path}")
            return Response(
                {'error': '文件不存在'}, 
                status=status.HTTP_404_NOT_FOUND
            )
        except PermissionError:
            logger.error(f"无权限访问文件: {file_path}")
            return Response(
                {'error': '无权限访问文件'}, 
                status=status.HTTP_403_FORBIDDEN
            )
        except Exception as e:
            logger.error(f"文档下载失败: {str(e)}", exc_info=True)
            return Response(
                {'error': f'下载失败: {str(e)}'}, 
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )



class ModelConfigViewSet(viewsets.ModelViewSet):
    """模型配置视图集"""
    queryset = ModelConfig.objects.all()
    serializer_class = ModelConfigSerializer
    permission_classes = [AllowAny]
    
    def destroy(self, request, *args, **kwargs):
        """删除模型配置"""
        try:
            instance = self.get_object()
            logger.info(f"删除模型配置: {instance.id} - {instance.name}")
            self.perform_destroy(instance)
            return Response(status=status.HTTP_204_NO_CONTENT)
        except Exception as e:
            logger.error(f"删除模型配置失败: {str(e)}", exc_info=True)
            return Response(
                {'error': f'删除失败: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    @action(detail=True, methods=['post'])
    def activate(self, request, pk=None):
        """激活指定的模型配置，并同步更新 ModelCatalog.is_visible"""
        config = self.get_object()
        # 仅禁用同一 provider 的其他配置
        ModelConfig.objects.filter(provider=config.provider, is_active=True).exclude(pk=config.pk).update(is_active=False)
        # 启用当前配置
        config.is_active = True
        config.save()

        # 同步更新 ModelCatalog.is_visible
        # 当某个厂商有启用的配置时，对应的 ModelCatalog 应该可见
        try:
            catalog = ModelCatalog.objects.get(model_id=config.provider)
            catalog.is_visible = True
            catalog.save(update_fields=['is_visible'])
            logger.info(f"已自动启用 ModelCatalog: {catalog.model_id} (is_visible=True)")
        except ModelCatalog.DoesNotExist:
            logger.warning(f"ModelCatalog 中不存在 model_id={config.provider}，跳过同步")

        serializer = self.get_serializer(config)
        return Response(serializer.data)

    @action(detail=True, methods=['post'])
    def deactivate(self, request, pk=None):
        """停用指定的模型配置，并检查是否需要同步更新 ModelCatalog.is_visible"""
        config = self.get_object()
        config.is_active = False
        config.save(update_fields=['is_active'])

        # 同步更新 ModelCatalog.is_visible
        # 当某个厂商没有任何启用的配置时，对应的 ModelCatalog 应该不可见
        has_active_configs = ModelConfig.objects.filter(
            provider=config.provider,
            is_active=True
        ).exists()

        try:
            catalog = ModelCatalog.objects.get(model_id=config.provider)
            if not has_active_configs:
                catalog.is_visible = False
                catalog.save(update_fields=['is_visible'])
                logger.info(f"已自动停用 ModelCatalog: {catalog.model_id} (is_visible=False)")
        except ModelCatalog.DoesNotExist:
            logger.warning(f"ModelCatalog 中不存在 model_id={config.provider}，跳过同步")

        serializer = self.get_serializer(config)
        return Response(serializer.data)

    @action(detail=False, methods=['get'])
    def active(self, request):
        """获取当前启用的模型配置"""
        config = ModelConfig.objects.filter(is_active=True).first()
        if config:
            serializer = self.get_serializer(config)
            return Response(serializer.data)
        return Response({'message': '没有启用的模型配置'}, status=status.HTTP_404_NOT_FOUND)
    
    @action(detail=False, methods=['get'])
    def presets(self, request):
        """获取预设模型配置"""
        presets = [
            {
                'name': '智谱AI GLM-4',
                'provider': 'zhipu',
                'api_url': 'https://open.bigmodel.cn/api/paas/v4',
                'model_name': 'glm-4',
                'max_tokens': 2000,
                'temperature': 0.7
            },
            {
                'name': 'OpenAI GPT-3.5',
                'provider': 'openai',
                'api_url': 'https://api.openai.com/v1',
                'model_name': 'gpt-3.5-turbo',
                'max_tokens': 2000,
                'temperature': 0.7
            },
            {
                'name': 'OpenAI GPT-4',
                'provider': 'openai',
                'api_url': 'https://api.openai.com/v1',
                'model_name': 'gpt-4',
                'max_tokens': 2000,
                'temperature': 0.7
            },
            {
                'name': 'DeepSeek Chat',
                'provider': 'deepseek',
                'api_url': 'https://api.deepseek.com/v1',
                'model_name': 'deepseek-chat',
                'max_tokens': 2000,
                'temperature': 0.7
            },
            {
                'name': 'OpenRouter GPT-4o',
                'provider': 'openrouter',
                'api_url': 'https://openrouter.ai/api/v1',
                'model_name': 'openai/gpt-4o',
                'max_tokens': 4000,
                'temperature': 0.7
            }
        ]
        return Response(presets)



@method_decorator(csrf_exempt, name='dispatch')
class VectorSearchView(APIView):
    """向量搜索视图"""
    permission_classes = [AllowAny]
    
    def post(self, request):
        """执行向量搜索"""
        collection_name = request.data.get('collection_name', 'default')
        query = request.data.get('query', '').strip()
        top_k = request.data.get('top_k', 5)
        
        if not query:
            return Response(
                {'error': '请提供搜索查询'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            vector_service = VectorDatabaseService()
            results = vector_service.search(collection_name, query, top_k=top_k)
            
            return Response({
                'query': query,
                'results': results,
                'total': len(results)
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            logger.error(f"向量搜索失败: {str(e)}", exc_info=True)
            return Response(
                {'error': f'搜索失败: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


@method_decorator(csrf_exempt, name='dispatch')
class RAGQueryView(APIView):
    """RAG 查询视图 - 检索增强生成"""
    permission_classes = [AllowAny]
    
    def post(self, request):
        """执行 RAG 查询"""
        collection_name = request.data.get('collection_name', 'default')
        query = request.data.get('query', '').strip()
        top_k = request.data.get('top_k', 3)
        use_llm = request.data.get('use_llm', True)
        
        if not query:
            return Response(
                {'error': '请提供查询内容'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            vector_service = VectorDatabaseService()
            rag_result = vector_service.rag_query(collection_name, query, top_k=top_k)
            
            # 从集合名称中提取知识库 ID（如果是知识库集合）
            knowledge_base = None
            if collection_name.startswith('kb_'):
                kb_id = collection_name.split('_')[1]
                try:
                    knowledge_base = KnowledgeBase.objects.get(id=kb_id)
                except KnowledgeBase.DoesNotExist:
                    pass
            
            # 如果需要使用 LLM 生成回答，且有上下文或知识库描述
            if use_llm and (rag_result['context'] or (knowledge_base and knowledge_base.description)):
                try:
                    from openai import OpenAI
                    # 连接智谱 GLM-4 API
                    client = OpenAI(
                        base_url=settings.SF_DEEPSEEK_API_URL,  # 智谱 API 端点
                        api_key=settings.SF_DEEPSEEK_API_KEY   # 智谱 API 密钥
                    )
                    
                    # 构建完整上下文，包括知识库描述（如果有）
                    full_context = ""
                    if knowledge_base and knowledge_base.description:
                        full_context += f"知识库描述：\n{knowledge_base.description}\n\n"
                    if rag_result['context']:
                        full_context += f"相关文档内容：\n{rag_result['context']}"
                    
                    # 构建提示词
                    prompt = f"""基于以下内容回答问题。

问题: {query}

{full_context}

请根据上述内容回答问题。如果内容中没有相关信息，请说明。"""
                    
                    response = client.chat.completions.create(
                        model=settings.SF_MODEL_NAME,  # 智谱模型名称，默认为 glm-4
                        messages=[
                            {"role": "system", "content": "你是一个专业的文档问答助手，请基于提供的内容准确回答问题。"},
                            {"role": "user", "content": prompt}
                        ],
                        max_tokens=2000,
                        temperature=0.7,
                        top_p=0.9
                    )
                    
                    rag_result['answer'] = response.choices[0].message.content
                    logger.info(f"RAG 查询成功，已使用智谱 GLM-4 生成回答")
                    
                except Exception as e:
                    logger.error(f"智谱 GLM-4 生成回答失败: {str(e)}")
                    rag_result['answer'] = None
                    rag_result['llm_error'] = str(e)
            
            return Response(rag_result, status=status.HTTP_200_OK)
            
        except Exception as e:
            logger.error(f"RAG 查询失败: {str(e)}", exc_info=True)
            return Response(
                {'error': f'查询失败: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


@method_decorator(csrf_exempt, name='dispatch')
class VectorCollectionView(APIView):
    """向量集合管理视图"""
    permission_classes = [AllowAny]
    
    def get(self, request):
        """列出所有集合"""
        try:
            vector_service = VectorDatabaseService()
            collections = vector_service.list_collections()
            
            # 获取每个集合的统计信息
            collection_stats = []
            for col_name in collections:
                stats = vector_service.get_collection_stats(col_name)
                if stats:
                    collection_stats.append(stats)
            
            return Response({
                'collections': collection_stats,
                'total': len(collection_stats)
            }, status=status.HTTP_200_OK)
            
        except Exception as e:
            logger.error(f"获取集合列表失败: {str(e)}")
            return Response(
                {'error': f'获取集合列表失败: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    def post(self, request):
        """创建新集合"""
        collection_name = request.data.get('name', '').strip()
        
        if not collection_name:
            return Response(
                {'error': '请提供集合名称'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            vector_service = VectorDatabaseService()
            collection = vector_service.get_or_create_collection(collection_name)
            
            return Response({
                'message': f'集合 {collection_name} 创建成功',
                'name': collection_name
            }, status=status.HTTP_201_CREATED)
            
        except Exception as e:
            logger.error(f"创建集合失败: {str(e)}")
            return Response(
                {'error': f'创建集合失败: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    def delete(self, request):
        """删除集合"""
        collection_name = request.data.get('name', '').strip()
        
        if not collection_name:
            return Response(
                {'error': '请提供集合名称'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            vector_service = VectorDatabaseService()
            success = vector_service.delete_collection(collection_name)
            
            if success:
                return Response({
                    'message': f'集合 {collection_name} 删除成功'
                }, status=status.HTTP_200_OK)
            else:
                return Response(
                    {'error': '删除集合失败'},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )
                
        except Exception as e:
            logger.error(f"删除集合失败: {str(e)}")
            return Response(
                {'error': f'删除集合失败: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


@method_decorator(csrf_exempt, name='dispatch')
class VectorDocumentView(APIView):
    """向量文档管理视图"""
    permission_classes = [AllowAny]
    
    def post(self, request):
        """添加文档到向量数据库"""
        collection_name = request.data.get('collection_name', 'default')
        
        if 'file' not in request.FILES:
            return Response(
                {'error': '请上传文件'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        uploaded_file = request.FILES['file']
        
        # 文件验证
        is_valid, error_msg = validate_file_size(uploaded_file, max_size_mb=10)
        if not is_valid:
            return Response({'error': error_msg}, status=status.HTTP_400_BAD_REQUEST)
        
        is_valid, error_msg = validate_file_type(uploaded_file, ['docx'])
        if not is_valid:
            return Response({'error': error_msg}, status=status.HTTP_400_BAD_REQUEST)
        
        # 保存文件
        file_path = default_storage.save(
            f'uploads/{uploaded_file.name}',
            uploaded_file
        )
        full_path = os.path.join(settings.MEDIA_ROOT, file_path)
        
        try:
            vector_service = VectorDatabaseService()
            
            # 生成文档 ID
            import hashlib
            import time
            document_id = hashlib.md5(f"{uploaded_file.name}_{time.time()}".encode()).hexdigest()
            
            # 添加到向量数据库
            metadata = {
                'filename': uploaded_file.name,
                'upload_time': time.time()
            }
            
            success = vector_service.add_document(
                collection_name,
                document_id,
                full_path,
                metadata
            )
            
            # 清理临时文件
            if os.path.exists(full_path):
                os.remove(full_path)
            
            if success:
                return Response({
                    'message': '文档添加成功',
                    'document_id': document_id,
                    'collection_name': collection_name
                }, status=status.HTTP_201_CREATED)
            else:
                return Response(
                    {'error': '文档添加失败'},
                    status=status.HTTP_500_INTERNAL_SERVER_ERROR
                )
                
        except Exception as e:
            logger.error(f"添加文档到向量数据库失败: {str(e)}", exc_info=True)
            # 清理临时文件
            if os.path.exists(full_path):
                os.remove(full_path)
            return Response(
                {'error': f'添加文档失败: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )
    
    def delete(self, request):
        """从向量数据库删除文档"""
        collection_name = request.data.get('collection_name', 'default')
        document_id = request.data.get('document_id', '').strip()
        
        if not document_id:
            return Response(
                {'error': '请提供文档 ID'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            vector_service = VectorDatabaseService()
            success = vector_service.delete_document(collection_name, document_id)
            
            if success:
                return Response({
                    'message': f'文档 {document_id} 删除成功'
                }, status=status.HTTP_200_OK)
            else:
                return Response(
                    {'error': '删除文档失败或文档不存在'},
                    status=status.HTTP_404_NOT_FOUND
                )
                
        except Exception as e:
            logger.error(f"删除向量文档失败: {str(e)}")
            return Response(
                {'error': f'删除文档失败: {str(e)}'},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


@method_decorator(csrf_exempt, name='dispatch')
class StreamChatView(APIView):
    """流式聊天视图 - 支持思维链实时展示"""
    permission_classes = [AllowAny]
    
    def post(self, request):
        """流式聊天接口"""
        from django.http import StreamingHttpResponse
        import json
        
        message = request.data.get('message', '').strip()
        selected_model = request.data.get('model', 'zhipu')
        selected_model, selected_provider, model_name_override, catalog = resolve_model_selection(selected_model)
        knowledge_base_ids = request.data.get('knowledge_base_ids', [])
        has_file = request.data.get('hasFile', False)
        nickname = (request.data.get('nickname') or '').strip()
        region = (request.data.get('region') or '').strip()

        if (not nickname or nickname == "匿名") and getattr(request.user, "is_authenticated", False):
            nickname = getattr(request.user, "username", "") or "匿名"

        payload_user_id = request.data.get("user_id") or request.data.get("userId")
        
        if not message:
            return Response(
                {'error': '请输入消息'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # ChatView 里已有同类校验，这里保持一致
        if catalog and not catalog.is_visible:
            return Response(
                {"error": "该模型已被超级管理员关闭，暂不可用"},
                status=status.HTTP_403_FORBIDDEN,
            )

        # 验证用户是否有权限使用该模型
        if request.user.is_authenticated and request.user.username != getattr(settings, 'SUPER_ADMIN_USERNAME', 'caihd'):
            has_permission = UserModelAllocation.objects.filter(
                user=request.user,
                model_id=str(selected_model).strip()
            ).exists()

            if not has_permission:
                logger.warning(f"用户 {request.user.username} 尝试使用未分配的模型: {selected_model}")
                return Response(
                    {"error": "您没有权限使用此模型，请联系管理员分配"},
                    status=status.HTTP_403_FORBIDDEN,
                )

        def generate_stream():
            """生成流式响应"""
            reply_parts = []
            try:
                from openai import OpenAI
                config = None

                # 构建系统提示（包含思维链指示）
                system_prompt = """你是一个专业的AI助手，可以帮助用户解答各种问题。

【重要】回答格式要求：
- 在回答问题之前，请先在 <think></think> 标签内展示你的思考过程
- 思考过程应包括：问题分析、关键点梳理、解决思路
- 思考完成后，在标签外给出最终的简洁答案

示例格式：
<think>
让我分析一下这个问题...
1. 首先...
2. 其次...
3. 因此...
</think>

这是我的最终答案..."""
                
                # 根据模型选择配置
                if selected_provider == 'openrouter':
                    client = OpenAI(
                        base_url=settings.OPENROUTER_API_URL,
                        api_key=settings.OPENROUTER_API_KEY
                    )
                    model_name = model_name_override or settings.OPENROUTER_MODEL_NAME
                    extra_headers = {}
                    if settings.OPENROUTER_SITE_URL:
                        extra_headers["HTTP-Referer"] = settings.OPENROUTER_SITE_URL
                    if settings.OPENROUTER_SITE_NAME:
                        extra_headers["X-Title"] = settings.OPENROUTER_SITE_NAME
                    extra_body = None
                elif selected_provider == 'moonshot':
                    moonshot_base = settings.MOONSHOT_API_URL.replace('/chat/completions', '')
                    logger.info(f"Moonshot 流式请求, base_url: {moonshot_base}, model: {model_name_override or settings.MOONSHOT_MODEL_NAME}")
                    client = OpenAI(
                        base_url=moonshot_base,
                        api_key=settings.MOONSHOT_API_KEY
                    )
                    model_name = model_name_override or settings.MOONSHOT_MODEL_NAME
                    extra_headers = None
                    extra_body = None
                elif selected_provider == 'siliconflow':
                    config = (
                        ModelConfig.objects.filter(provider="siliconflow")
                        .order_by("-is_active", "-updated_at", "-id")
                        .first()
                    )
                    if config:
                        base_url = config.api_url
                        api_key = config.api_key
                        model_name = model_name_override or config.model_name
                        extra_headers = config.extra_headers or None
                        extra_body = config.extra_params or None
                    else:
                        base_url = settings.SILICONFLOW_API_URL
                        api_key = settings.SILICONFLOW_API_KEY
                        model_name = model_name_override or settings.SILICONFLOW_MODEL_NAME
                        extra_headers = None
                        extra_body = {
                            "enable_thinking": False,
                            "thinking_budget": 4096,
                            "min_p": 0.05,
                            "top_k": 50,
                            "response_format": {"type": "text"},
                        }
                    client = OpenAI(base_url=base_url, api_key=api_key)
                elif selected_provider == 'deepseek':
                    config = (
                        ModelConfig.objects.filter(provider="deepseek")
                        .order_by("-is_active", "-updated_at", "-id")
                        .first()
                    )
                    if config:
                        base_url = config.api_url
                        api_key = config.api_key
                        model_name = model_name_override or config.model_name
                        extra_headers = config.extra_headers or None
                        extra_body = config.extra_params or None
                    else:
                        base_url = settings.DEEPSEEK_R1_API_URL
                        api_key = settings.DEEPSEEK_R1_API_KEY
                        model_name = model_name_override or settings.DEEPSEEK_R1_MODEL_NAME
                        extra_headers = None
                        extra_body = {
                            "enable_thinking": False,
                            "thinking_budget": 4096,
                            "min_p": 0.05,
                            "top_k": 50,
                            "response_format": {"type": "text"},
                        }
                    client = OpenAI(base_url=base_url, api_key=api_key)
                else:
                    config = (
                        ModelConfig.objects.filter(provider=str(selected_provider).strip())
                        .order_by("-is_active", "-updated_at", "-id")
                        .first()
                    )
                    if config:
                        base_url = config.api_url
                        api_key = config.api_key
                        model_name = model_name_override or config.model_name
                        extra_headers = config.extra_headers or None
                        extra_body = config.extra_params or None
                    else:
                        base_url = settings.SF_DEEPSEEK_API_URL
                        api_key = settings.SF_DEEPSEEK_API_KEY
                        model_name = model_name_override or settings.SF_MODEL_NAME
                        extra_headers = None
                        extra_body = None
                    client = OpenAI(base_url=base_url, api_key=api_key)
                
                # 创建流式请求
                stream_kwargs = {
                    'model': model_name,
                    'messages': [
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": message}
                    ],
                    'max_tokens': 4000,
                    'temperature': 0.7,
                    'stream': True
                }
                
                if extra_headers:
                    stream_kwargs['extra_headers'] = extra_headers
                if extra_body:
                    stream_kwargs['extra_body'] = extra_body
                
                response = client.chat.completions.create(**stream_kwargs)

                # 流式输出
                input_tokens = 0
                output_tokens = 0
                for chunk in response:
                    if chunk.choices and chunk.choices[0].delta.content:
                        content = chunk.choices[0].delta.content
                        reply_parts.append(content)
                        yield f"data: {json.dumps({'content': content}, ensure_ascii=False)}\n\n"
                    # 捕获 token 使用量（在流式响应结束时）
                    if hasattr(chunk, 'usage') and chunk.usage:
                        input_tokens = chunk.usage.prompt_tokens or 0
                        output_tokens = chunk.usage.completion_tokens or 0
                        logger.info(f"Token使用: input={input_tokens}, output={output_tokens}")

                log_inquiry(
                    user=request.user,
                    user_id=getattr(request.user, "user_id", None) or payload_user_id,
                    nickname=nickname or "匿名",
                    region=region or "",
                    question=message,
                    answer="".join(reply_parts),
                    model_id=model_name,
                    model_display_name=(config.name if config else None) or model_name,
                    knowledge_base_ids=knowledge_base_ids,
                    has_file=has_file,
                    deep_think=False,
                    is_public=True,
                    input_tokens=input_tokens,
                    output_tokens=output_tokens,
                )

                yield f"data: {json.dumps({'done': True}, ensure_ascii=False)}\n\n"
                
            except Exception as e:
                logger.error(f"流式聊天错误: {str(e)}", exc_info=True)
                yield f"data: {json.dumps({'error': str(e)}, ensure_ascii=False)}\n\n"
        
        response = StreamingHttpResponse(
            generate_stream(),
            content_type='text/event-stream'
        )
        response['Cache-Control'] = 'no-cache'
        response['X-Accel-Buffering'] = 'no'
        return response


@method_decorator(csrf_exempt, name='dispatch')
class TokenUsageView(APIView):
    """Token 使用统计视图"""
    permission_classes = [AllowAny]

    def get(self, request):
        """获取用户的 Token 使用统计"""
        from django.db.models import Sum, Count
        from django.utils import timezone
        from datetime import timedelta, date
        import calendar

        # 获取当前用户（支持 JWT 和 session 认证）
        user = request.user
        if user.is_anonymous:
            # 尝试从 JWT token 获取用户
            auth_header = request.META.get('HTTP_AUTHORIZATION', '')
            if auth_header.startswith('Bearer '):
                from rest_framework_simplejwt.authentication import JWTAuthentication
                try:
                    jwt_auth = JWTAuthentication()
                    authenticated = jwt_auth.authenticate(request)
                    if authenticated:
                        user = authenticated[0]
                except Exception as e:
                    logger.warning(f"JWT 认证失败: {str(e)}")

        if user.is_anonymous:
            return Response(
                {'error': '请先登录'},
                status=status.HTTP_401_UNAUTHORIZED
            )

        # 获取查询参数
        days = int(request.GET.get('days', 30))  # 默认30天
        model_id = request.GET.get('model_id', None)

        # 计算日期范围
        end_date = timezone.now().date()
        start_date = end_date - timedelta(days=days)

        # 构建查询条件
        queryset = TokenUsage.objects.filter(
            user=user,
            date__gte=start_date,
            date__lte=end_date
        )

        if model_id:
            queryset = queryset.filter(model_id=model_id)

        # 总体统计
        total_stats = queryset.aggregate(
            total_input_tokens=Sum('input_tokens'),
            total_output_tokens=Sum('output_tokens'),
            total_tokens=Sum('total_tokens'),
            total_requests=Count('id'),
        )

        # 按模型统计
        model_stats = (
            queryset.values('model_id', 'model_name')
            .annotate(
                total_input_tokens=Sum('input_tokens'),
                total_output_tokens=Sum('output_tokens'),
                total_tokens=Sum('total_tokens'),
                total_requests=Count('id'),
            )
            .order_by('-total_tokens')
        )

        # 按日期和模型统计（用于折线图）
        date_stats = (
            queryset.values('date', 'model_id', 'model_name')
            .annotate(
                total_input_tokens=Sum('input_tokens'),
                total_output_tokens=Sum('output_tokens'),
                total_tokens=Sum('total_tokens'),
                total_requests=Count('id'),
            )
            .order_by('date', 'model_id')
        )

        # 今日统计
        today = timezone.now().date()
        today_stats = queryset.filter(date=today).aggregate(
            total_input_tokens=Sum('input_tokens'),
            total_output_tokens=Sum('output_tokens'),
            total_tokens=Sum('total_tokens'),
            total_requests=Count('id'),
        )

        # 本月统计
        today = timezone.now().date()
        month_start = date(today.year, today.month, 1)
        month_stats = queryset.filter(date__gte=month_start).aggregate(
            total_input_tokens=Sum('input_tokens'),
            total_output_tokens=Sum('output_tokens'),
            total_tokens=Sum('total_tokens'),
            total_requests=Count('id'),
        )

        # 最近记录
        recent_records = queryset.order_by('-created_at')[:20]

        # 构建响应数据
        response_data = {
            'summary': {
                'total_input_tokens': total_stats['total_input_tokens'] or 0,
                'total_output_tokens': total_stats['total_output_tokens'] or 0,
                'total_tokens': total_stats['total_tokens'] or 0,
                'total_requests': total_stats['total_requests'] or 0,
            },
            'today': {
                'total_input_tokens': today_stats['total_input_tokens'] or 0,
                'total_output_tokens': today_stats['total_output_tokens'] or 0,
                'total_tokens': today_stats['total_tokens'] or 0,
                'total_requests': today_stats['total_requests'] or 0,
            },
            'this_month': {
                'total_input_tokens': month_stats['total_input_tokens'] or 0,
                'total_output_tokens': month_stats['total_output_tokens'] or 0,
                'total_tokens': month_stats['total_tokens'] or 0,
                'total_requests': month_stats['total_requests'] or 0,
            },
            'by_model': list(model_stats),
            'by_date': [
                {
                    'date': str(item['date']),
                    'model_id': item['model_id'],
                    'model_name': item['model_name'],
                    'total_input_tokens': item['total_input_tokens'] or 0,
                    'total_output_tokens': item['total_output_tokens'] or 0,
                    'total_tokens': item['total_tokens'] or 0,
                    'total_requests': item['total_requests'] or 0,
                }
                for item in date_stats
            ],
            'recent_records': [
                {
                    'id': record.id,
                    'model_id': record.model_id,
                    'model_name': record.model_name,
                    'input_tokens': record.input_tokens,
                    'output_tokens': record.output_tokens,
                    'total_tokens': record.total_tokens,
                    'created_at': record.created_at.isoformat(),
                }
                for record in recent_records
            ],
            'period': {
                'start_date': str(start_date),
                'end_date': str(end_date),
                'days': days,
            }
        }

        return Response(response_data, status=status.HTTP_200_OK)


@method_decorator(csrf_exempt, name='dispatch')
class TokenUsageRecordView(APIView):
    """记录 Token 使用量"""
    permission_classes = [AllowAny]

    def post(self, request):
        """记录一次 Token 使用"""
        from django.utils import timezone

        # 获取当前用户
        user = request.user
        if user.is_anonymous:
            auth_header = request.META.get('HTTP_AUTHORIZATION', '')
            if auth_header.startswith('Bearer '):
                from rest_framework_simplejwt.authentication import JWTAuthentication
                try:
                    jwt_auth = JWTAuthentication()
                    authenticated = jwt_auth.authenticate(request)
                    if authenticated:
                        user = authenticated[0]
                except Exception as e:
                    logger.warning(f"JWT 认证失败: {str(e)}")

        if user.is_anonymous:
            return Response(
                {'error': '请先登录'},
                status=status.HTTP_401_UNAUTHORIZED
            )

        # 获取请求数据
        model_id = request.data.get('model_id')
        model_name = request.data.get('model_name')
        input_tokens = request.data.get('input_tokens', 0)
        output_tokens = request.data.get('output_tokens', 0)

        if not model_id or not model_name:
            return Response(
                {'error': '缺少必要参数: model_id, model_name'},
                status=status.HTTP_400_BAD_REQUEST
            )

        # 创建记录
        total_tokens = input_tokens + output_tokens
        token_usage = TokenUsage.objects.create(
            user=user,
            model_id=model_id,
            model_name=model_name,
            input_tokens=input_tokens,
            output_tokens=output_tokens,
            total_tokens=total_tokens,
        )

        logger.info(f"记录 Token 使用: 用户={user.username}, 模型={model_name}, tokens={total_tokens}")

        return Response({
            'id': token_usage.id,
            'total_tokens': token_usage.total_tokens,
        }, status=status.HTTP_201_CREATED)
