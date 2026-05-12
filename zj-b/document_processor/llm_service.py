"""
大模型统一调用服务
支持 OpenAI / DeepSeek / 智谱 GLM-4 / 讯飞星火
"""
import logging
from openai import OpenAI
from django.conf import settings

logger = logging.getLogger('document_processor')


class LLMService:
    """大模型统一调用服务"""
    
    def __init__(self, model_type='zhipu'):
        """
        初始化 LLM 服务
        
        Args:
            model_type: 模型类型 ('zhipu', 'openai', 'deepseek', 'xfyun', 'openrouter')
        """
        self.model_type = model_type
        self.client = None
        self.extra_headers = {}
        self._init_client()
    
    def _init_client(self):
        """初始化客户端"""
        if self.model_type == 'zhipu':
            self.client = OpenAI(
                base_url=settings.SF_DEEPSEEK_API_URL,
                api_key=settings.SF_DEEPSEEK_API_KEY
            )
            self.model_name = settings.SF_MODEL_NAME
        elif self.model_type == 'siliconflow':
            self.client = OpenAI(
                base_url=settings.SILICONFLOW_API_URL,
                api_key=settings.SILICONFLOW_API_KEY
            )
            self.model_name = settings.SILICONFLOW_MODEL_NAME
        elif self.model_type == 'openai':
            self.client = OpenAI(api_key=settings.OPENAI_API_KEY)
            self.model_name = 'gpt-3.5-turbo'
        elif self.model_type == 'deepseek':
            self.client = OpenAI(
                base_url='https://api.deepseek.com/v1',
                api_key=settings.DEEPSEEK_API_KEY
            )
            self.model_name = 'deepseek-chat'
        elif self.model_type == 'openrouter':
            self.client = OpenAI(
                base_url=settings.OPENROUTER_API_URL,
                api_key=settings.OPENROUTER_API_KEY
            )
            self.model_name = settings.OPENROUTER_MODEL_NAME
            # OpenRouter 需要额外的 headers
            if settings.OPENROUTER_SITE_URL or settings.OPENROUTER_SITE_NAME:
                self.extra_headers = {}
                if settings.OPENROUTER_SITE_URL:
                    self.extra_headers["HTTP-Referer"] = settings.OPENROUTER_SITE_URL
                if settings.OPENROUTER_SITE_NAME:
                    self.extra_headers["X-Title"] = settings.OPENROUTER_SITE_NAME
        elif self.model_type == 'moonshot':
            self.client = OpenAI(
                base_url=settings.MOONSHOT_API_URL,
                api_key=settings.MOONSHOT_API_KEY
            )
            self.model_name = settings.MOONSHOT_MODEL_NAME
        elif self.model_type == 'xfyun':
            # 讯飞星火使用 WebSocket，不需要 OpenAI 客户端
            self.client = None
            self.model_name = 'spark'
        else:
            # 未知模型类型，使用默认值
            self.client = None
            self.model_name = 'unknown'
    
    def chat(self, messages, temperature=0.7, max_tokens=2000, extra_body=None):
        """
        对话接口
        
        Args:
            messages: 消息列表 [{"role": "user", "content": "..."}]
            temperature: 温度参数
            max_tokens: 最大 token 数
        
        Returns:
            str: 模型回复
        """
        try:
            if self.model_type == 'xfyun':
                # 讯飞星火使用 WebSocket
                return self._call_xfyun(messages)
            
            # 构建请求参数
            kwargs = {
                "model": self.model_name,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens
            }
            
            # 如果有额外的 headers（如 OpenRouter），添加进去
            if self.extra_headers:
                kwargs["extra_headers"] = self.extra_headers
            if extra_body:
                kwargs["extra_body"] = extra_body
            
            response = self.client.chat.completions.create(**kwargs)
            
            return response.choices[0].message.content
            
        except Exception as e:
            logger.error(f"LLM 调用失败: {str(e)}", exc_info=True)
            raise
    
    def _call_xfyun(self, messages):
        """调用讯飞星火（WebSocket）"""
        # 这里可以复用 views.py 中的实现
        pass
    
    def summarize(self, text, max_length=500):
        """
        文本摘要
        
        Args:
            text: 原文
            max_length: 摘要最大长度
        
        Returns:
            str: 摘要
        """
        messages = [
            {"role": "system", "content": "你是一个专业的文本摘要助手。"},
            {"role": "user", "content": f"请为以下文本生成简洁的摘要（不超过{max_length}字）：\n\n{text}"}
        ]
        
        return self.chat(messages, temperature=0.3)
    
    def extract_keywords(self, text, num_keywords=10):
        """
        提取关键词
        
        Args:
            text: 原文
            num_keywords: 关键词数量
        
        Returns:
            list: 关键词列表
        """
        messages = [
            {"role": "system", "content": "你是一个关键词提取专家。"},
            {"role": "user", "content": f"请从以下文本中提取{num_keywords}个最重要的关键词，用逗号分隔：\n\n{text}"}
        ]
        
        result = self.chat(messages, temperature=0.3)
        keywords = [k.strip() for k in result.split(',')]
        return keywords[:num_keywords]
    
    def analyze_meeting(self, meeting_text):
        """
        会议记录分析
        
        Args:
            meeting_text: 会议记录文本
        
        Returns:
            dict: 分析结果
        """
        prompt = f"""请分析以下会议记录，提取关键信息：

会议记录：
{meeting_text}

请按以下格式输出（使用 JSON 格式）：
{{
    "summary": "会议摘要（200字以内）",
    "key_points": ["要点1", "要点2", "要点3"],
    "tasks": ["任务1", "任务2"],
    "decisions": ["决策1", "决策2"],
    "participants": ["参与人1", "参与人2"],
    "topics": ["主题1", "主题2"]
}}
"""
        
        messages = [
            {"role": "system", "content": "你是一个专业的会议记录分析助手。"},
            {"role": "user", "content": prompt}
        ]
        
        result = self.chat(messages, temperature=0.3, max_tokens=2000)
        
        # 尝试解析 JSON
        try:
            import json
            # 提取 JSON 部分
            start = result.find('{')
            end = result.rfind('}') + 1
            if start != -1 and end > start:
                json_str = result[start:end]
                return json.loads(json_str)
        except Exception as e:
            logger.warning(f"JSON 解析失败: {str(e)}")
        
        # 如果解析失败，返回原始文本
        return {
            "summary": result,
            "key_points": [],
            "tasks": [],
            "decisions": [],
            "participants": [],
            "topics": []
        }
    
    def rag_query(self, query, context, max_tokens=2000):
        """
        RAG 查询（检索增强生成）
        
        Args:
            query: 用户问题
            context: 检索到的上下文
            max_tokens: 最大 token 数
        
        Returns:
            str: 回答
        """
        prompt = f"""基于以下检索到的文档内容回答问题。

问题: {query}

相关文档内容:
{context}

请根据上述内容详细回答问题。如果内容中没有相关信息，请说明。"""
        
        messages = [
            {"role": "system", "content": "你是一个专业的知识库问答助手。"},
            {"role": "user", "content": prompt}
        ]
        
        return self.chat(messages, temperature=0.7, max_tokens=max_tokens)
    
    def optimize_document(self, text):
        """
        文档优化
        
        Args:
            text: 原文
        
        Returns:
            str: 优化后的文本
        """
        messages = [
            {"role": "system", "content": "你是一个专业的文档优化助手。"},
            {"role": "user", "content": f"请优化以下文档内容，使其更加清晰、专业、易读：\n\n{text}"}
        ]
        
        return self.chat(messages, temperature=0.5)
    
    def translate(self, text, target_lang='en'):
        """
        翻译
        
        Args:
            text: 原文
            target_lang: 目标语言 ('en', 'zh', 'ja', etc.)
        
        Returns:
            str: 翻译结果
        """
        lang_map = {
            'en': '英文',
            'zh': '中文',
            'ja': '日文',
            'ko': '韩文'
        }
        
        target_name = lang_map.get(target_lang, target_lang)
        
        messages = [
            {"role": "system", "content": f"你是一个专业的翻译助手。"},
            {"role": "user", "content": f"请将以下文本翻译成{target_name}：\n\n{text}"}
        ]
        
        return self.chat(messages, temperature=0.3)
