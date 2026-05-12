"""
会议记录分析服务
"""
import logging
from .llm_service import LLMService
from .document_service import DocumentService

logger = logging.getLogger('document_processor')


class MeetingService:
    """会议记录分析服务"""
    
    def __init__(self, model_type='zhipu'):
        """
        初始化会议服务
        
        Args:
            model_type: 使用的模型类型
        """
        self.llm = LLMService(model_type=model_type)
        self.doc_service = DocumentService()
    
    def analyze_meeting_text(self, meeting_text):
        """
        分析会议记录文本
        
        Args:
            meeting_text: 会议记录文本
        
        Returns:
            dict: 分析结果
        """
        try:
            # 使用 LLM 分析
            result = self.llm.analyze_meeting(meeting_text)
            
            # 确保所有字段都存在
            default_result = {
                'summary': '',
                'key_points': [],
                'tasks': [],
                'decisions': [],
                'participants': [],
                'topics': [],
                'keywords': []
            }
            
            default_result.update(result)
            
            # 提取关键词
            if not default_result['keywords']:
                try:
                    keywords = self.llm.extract_keywords(meeting_text, num_keywords=10)
                    default_result['keywords'] = keywords
                except Exception as e:
                    logger.warning(f"关键词提取失败: {str(e)}")
            
            return default_result
            
        except Exception as e:
            logger.error(f"会议分析失败: {str(e)}", exc_info=True)
            raise
    
    def analyze_meeting_file(self, file_path):
        """
        分析会议记录文件
        
        Args:
            file_path: 文件路径（支持 .docx, .pdf, .txt）
        
        Returns:
            dict: 分析结果
        """
        try:
            # 提取文本
            import os
            ext = os.path.splitext(file_path)[1].lower()
            
            if ext == '.txt':
                with open(file_path, 'r', encoding='utf-8') as f:
                    text = f.read()
            else:
                text = self.doc_service.extract_text(file_path)
            
            # 清理文本
            text = self.doc_service.clean_text(text)
            
            # 分析
            result = self.analyze_meeting_text(text)
            
            # 添加文件信息
            result['file_info'] = self.doc_service.get_file_info(file_path)
            result['original_text'] = text[:1000]  # 保留前1000字符
            
            return result
            
        except Exception as e:
            logger.error(f"会议文件分析失败: {str(e)}", exc_info=True)
            raise
    
    def export_meeting_analysis_to_word(self, analysis_result, output_path):
        """
        将会议分析结果导出为 Word 文档
        
        Args:
            analysis_result: 分析结果
            output_path: 输出路径
        
        Returns:
            str: 输出文件路径
        """
        try:
            # 构建文档内容
            content = []
            
            # 标题
            content.append({'type': 'heading', 'text': '会议记录分析报告', 'level': 0})
            
            # 会议摘要
            content.append({'type': 'heading', 'text': '一、会议摘要', 'level': 1})
            content.append({'type': 'paragraph', 'text': analysis_result.get('summary', '无')})
            
            # 关键要点
            content.append({'type': 'heading', 'text': '二、关键要点', 'level': 1})
            key_points = analysis_result.get('key_points', [])
            if key_points:
                for point in key_points:
                    content.append({'type': 'bullet', 'text': point})
            else:
                content.append({'type': 'paragraph', 'text': '无'})
            
            # 任务清单
            content.append({'type': 'heading', 'text': '三、任务清单', 'level': 1})
            tasks = analysis_result.get('tasks', [])
            if tasks:
                for task in tasks:
                    content.append({'type': 'bullet', 'text': task})
            else:
                content.append({'type': 'paragraph', 'text': '无'})
            
            # 决策事项
            content.append({'type': 'heading', 'text': '四、决策事项', 'level': 1})
            decisions = analysis_result.get('decisions', [])
            if decisions:
                for decision in decisions:
                    content.append({'type': 'bullet', 'text': decision})
            else:
                content.append({'type': 'paragraph', 'text': '无'})
            
            # 参与人员
            content.append({'type': 'heading', 'text': '五、参与人员', 'level': 1})
            participants = analysis_result.get('participants', [])
            if participants:
                content.append({'type': 'paragraph', 'text': '、'.join(participants)})
            else:
                content.append({'type': 'paragraph', 'text': '无'})
            
            # 讨论主题
            content.append({'type': 'heading', 'text': '六、讨论主题', 'level': 1})
            topics = analysis_result.get('topics', [])
            if topics:
                for topic in topics:
                    content.append({'type': 'bullet', 'text': topic})
            else:
                content.append({'type': 'paragraph', 'text': '无'})
            
            # 关键词
            content.append({'type': 'heading', 'text': '七、关键词', 'level': 1})
            keywords = analysis_result.get('keywords', [])
            if keywords:
                content.append({'type': 'paragraph', 'text': '、'.join(keywords)})
            else:
                content.append({'type': 'paragraph', 'text': '无'})
            
            # 创建 Word 文档
            return self.doc_service.create_word_document(
                content,
                output_path,
                title=None  # 标题已在内容中
            )
            
        except Exception as e:
            logger.error(f"导出 Word 失败: {str(e)}", exc_info=True)
            raise
    
    def extract_action_items(self, meeting_text):
        """
        提取行动项（任务）
        
        Args:
            meeting_text: 会议记录文本
        
        Returns:
            list: 行动项列表
        """
        prompt = f"""请从以下会议记录中提取所有行动项（任务），每个任务包含：
- 任务描述
- 负责人（如果有）
- 截止日期（如果有）

会议记录：
{meeting_text}

请以列表形式输出，每行一个任务。"""
        
        messages = [
            {"role": "system", "content": "你是一个任务提取专家。"},
            {"role": "user", "content": prompt}
        ]
        
        result = self.llm.chat(messages, temperature=0.3)
        
        # 解析任务列表
        tasks = [line.strip() for line in result.split('\n') if line.strip()]
        return tasks
    
    def generate_meeting_minutes(self, meeting_text, meeting_info=None):
        """
        生成正式的会议纪要
        
        Args:
            meeting_text: 会议记录文本
            meeting_info: 会议信息 {'title': '', 'date': '', 'location': ''}
        
        Returns:
            str: 会议纪要
        """
        meeting_info = meeting_info or {}
        
        prompt = f"""请根据以下会议记录生成正式的会议纪要：

会议信息：
- 会议主题：{meeting_info.get('title', '未指定')}
- 会议时间：{meeting_info.get('date', '未指定')}
- 会议地点：{meeting_info.get('location', '未指定')}

会议记录：
{meeting_text}

请生成包含以下部分的正式会议纪要：
1. 会议基本信息
2. 参会人员
3. 会议议程
4. 讨论内容
5. 决议事项
6. 后续行动
"""
        
        messages = [
            {"role": "system", "content": "你是一个专业的会议纪要撰写助手。"},
            {"role": "user", "content": prompt}
        ]
        
        return self.llm.chat(messages, temperature=0.5, max_tokens=3000)
