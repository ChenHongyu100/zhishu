import docx
import re
import os
import json
from openai import OpenAI
from django.conf import settings
from docx.oxml import OxmlElement
from docx.document import Document as _Document
from docx.text.paragraph import Paragraph
from docx.table import Table, _Cell
from docx.oxml.text.paragraph import CT_P
from docx.oxml.table import CT_Tbl


class DocumentProcessorService:
    """文档处理服务类 - 增强版
    
    新增功能：
    1. 智能内容识别：根据文档上下文自动识别占位符应该填充的内容
    2. 内容提取与映射：从文档中提取实际内容并建立映射关系
    3. 智能替换：根据变量名和上下文智能匹配并替换内容
    """
    
    def __init__(self):
        self.client = None
        self.content_map = {}  # 存储提取的内容映射
    
    def get_openai_client(self):
        """获取OpenAI客户端"""
        if self.client is not None:
            return self.client
        try:
            self.client = OpenAI(
                base_url=settings.SF_DEEPSEEK_API_URL,
                api_key=settings.SF_DEEPSEEK_API_KEY,
            )
            return self.client
        except TypeError as e:
            if "proxies" in str(e).lower():
                try:
                    import httpx
                    http_client = httpx.Client()
                    self.client = OpenAI(
                        base_url=settings.SF_DEEPSEEK_API_URL,
                        api_key=settings.SF_DEEPSEEK_API_KEY,
                        http_client=http_client,
                    )
                    return self.client
                except Exception as inner:
                    raise inner
            raise
    
    # ==================== 新增：智能内容提取功能 ====================
    
    def extract_content_from_document(self, doc):
        """使用AI从文档中提取实际内容
        
        Args:
            doc: Word文档对象
            
        Returns:
            dict: 提取的内容映射
        """
        try:
            content_map = self._extract_content_with_ai(doc)
            if content_map:
                print(f"✓ AI提取到 {len(content_map)} 个内容项")
                self.content_map = content_map
                return content_map
        except Exception as e:
            print(f"✗ AI提取失败: {str(e)}")
            return {}
    
    def _extract_content_with_ai(self, doc):
        """使用AI提取文档内容
        
        Args:
            doc: Word文档对象
            
        Returns:
            dict: 提取的内容映射
        """
        # 收集文档文本
        full_text = []
        for para in doc.paragraphs:
            if not self._is_toc_paragraph(para):
                text = para.text.strip()
                if text:
                    full_text.append(text)
        
        document_text = '\n'.join(full_text[:100])  # 限制长度
        
        # 调用AI
        client = self.get_openai_client()
        
        prompt = f"""请从以下文档中提取所有"标题：内容"格式的键值对。

文档内容：
{document_text}

要求：
1. 提取所有"标题：内容"或"标题: 内容"格式的信息
2. 忽略占位符（如XXX、____、待填等）
3. 返回JSON格式，键是标题，值是内容
4. 只返回JSON，不要其他说明

示例输出：
{{"姓名": "李明", "年龄": "28岁", "联系电话": "13812345678"}}
"""
        
        response = client.chat.completions.create(
            model=settings.SF_MODEL_NAME,
            messages=[
                {"role": "system", "content": "你是一个文档内容提取助手，擅长从文档中提取结构化信息。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.1,
        )
        
        result_text = response.choices[0].message.content.strip()
        
        # 解析JSON
        try:
            # 尝试提取JSON部分
            json_match = re.search(r'\{.*\}', result_text, re.DOTALL)
            if json_match:
                result_text = json_match.group(0)
            
            content_map = json.loads(result_text)
            return content_map
        except json.JSONDecodeError as e:
            print(f"⚠ AI返回的JSON解析失败: {str(e)}")
            print(f"AI返回内容: {result_text[:200]}")
            return {}
    


    def smart_match_content(self, variable_name, doc_content_map):
        """使用AI智能匹配变量名对应的内容
        
        Args:
            variable_name: 变量名
            doc_content_map: 文档内容映射
            
        Returns:
            str: 匹配的内容
        """
        # 直接匹配
        if variable_name in doc_content_map:
            return doc_content_map[variable_name]
        
        # 模糊匹配：查找包含关键词的内容
        for key, value in doc_content_map.items():
            if variable_name in key or key in variable_name:
                return value
        
        # 使用AI匹配
        if doc_content_map:
            try:
                ai_match = self._match_content_with_ai(variable_name, doc_content_map)
                if ai_match:
                    return ai_match
            except Exception as e:
                print(f"⚠ AI匹配失败 '{variable_name}': {str(e)}")
        
        return None
    
    def _match_content_with_ai(self, variable_name, doc_content_map):
        """使用AI匹配变量名对应的内容
        
        Args:
            variable_name: 变量名
            doc_content_map: 文档内容映射
            
        Returns:
            str: 匹配的内容，如果没有匹配返回None
        """
        # 准备可用内容列表
        available_content = {k: v for k, v in doc_content_map.items() if isinstance(v, str) and len(v) < 100}
        
        if not available_content:
            return None
        
        client = self.get_openai_client()
        
        prompt = f"""请从以下可用内容中，找出最适合填充变量"{variable_name}"的内容。

可用内容：
{json.dumps(available_content, ensure_ascii=False, indent=2)}

要求：
1. 根据变量名的语义，选择最合适的内容
2. 只返回内容值，不要返回键名
3. 如果没有合适的内容，返回"NONE"

变量名：{variable_name}
"""
        
        response = client.chat.completions.create(
            model=settings.SF_MODEL_NAME,
            messages=[
                {"role": "system", "content": "你是一个智能内容匹配助手。"},
                {"role": "user", "content": prompt}
            ],
            temperature=0.1,
            max_tokens=100,
        )
        
        result = response.choices[0].message.content.strip()
        
        if result == "NONE" or not result:
            return None
        
        # 验证返回的内容是否在可用内容中
        for value in available_content.values():
            if result in value or value in result:
                return value
        
        return result if len(result) < 100 else None
    
    def fill_placeholders_with_content(self, doc, content_mapping):
        """使用AI智能填充占位符
        
        Args:
            doc: Word文档对象
            content_mapping: 变量名到内容的映射字典
        
        Returns:
            填充次数
        """
        filled_count = 0
        
        # 在段落中查找并填充
        for para in doc.paragraphs:
            if self._is_toc_paragraph(para):
                continue
            
            full_text = self._get_paragraph_text(para)
            
            # 查找所有{{变量名}}格式的占位符
            placeholders = re.findall(r'\{\{([^}]+)\}\}', full_text)
            
            for var_name in placeholders:
                var_name = var_name.strip()
                
                # 查找对应的内容（使用AI智能匹配）
                content = content_mapping.get(var_name)
                if not content:
                    content = self.smart_match_content(var_name, content_mapping)
                
                if content:
                    placeholder = f"{{{{{var_name}}}}}"
                    start = full_text.find(placeholder)
                    if start != -1:
                        end = start + len(placeholder)
                        self._replace_text_range_preserving_format(para, start, end, str(content))
                        filled_count += 1
                        full_text = self._get_paragraph_text(para)
        
        # 在表格中查找并填充
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    for para in cell.paragraphs:
                        if self._is_toc_paragraph(para):
                            continue
                        
                        full_text = self._get_paragraph_text(para)
                        placeholders = re.findall(r'\{\{([^}]+)\}\}', full_text)
                        
                        for var_name in placeholders:
                            var_name = var_name.strip()
                            content = content_mapping.get(var_name)
                            if not content:
                                content = self.smart_match_content(var_name, content_mapping)
                            
                            if content:
                                placeholder = f"{{{{{var_name}}}}}"
                                start = full_text.find(placeholder)
                                if start != -1:
                                    end = start + len(placeholder)
                                    self._replace_text_range_preserving_format(para, start, end, str(content))
                                    filled_count += 1
                                    full_text = self._get_paragraph_text(para)
        
        return filled_count
    
    # ==================== 增强的主处理方法 ====================
    
    def process_document(self, doc_path, output_path, fill_content=False):
        """处理文档的主方法（增强版）
        
        Args:
            doc_path: 输入文档路径
            output_path: 输出文档路径
            fill_content: 是否自动填充内容（新增参数）
        """
        doc = docx.Document(doc_path)
        
        replaced_count = 0
        variables = []
        filled_count = 0
        content_map = {}
        
        # 如果需要填充内容，先提取原始文档的内容
        if fill_content:
            content_map = self.extract_content_from_document(doc)
            print(f"📝 提取到 {len(content_map)} 个内容项")
        
        # 第一阶段：将占位符转换为变量格式
        count, vars = self.replace_placeholders(doc)
        replaced_count += count
        variables.extend(vars)
        
        count, vars = self.replace_xxxx_with_previous_title(doc)
        replaced_count += count
        variables.extend([v for v in vars if v not in variables])
        
        count, vars = self.process_cover_table(doc)
        replaced_count += count
        variables.extend([v for v in vars if v not in variables])
        
        count, vars = self.replace_parenthetical_inline_tokens(doc)
        replaced_count += count
        variables.extend([v for v in vars if v not in variables])
        
        count, vars = self.replace_inline_tokens_with_context(doc)
        replaced_count += count
        variables.extend([v for v in vars if v not in variables])
        
        count, vars = self.replace_underlined_fields(doc)
        replaced_count += count
        variables.extend([v for v in vars if v not in variables])
        
        count, vars = self.rewrite_braced_placeholders_to_nearest_title(doc)
        replaced_count += count
        variables.extend([v for v in vars if v not in variables])
        
        table_replaced = self.replace_tables_with_titles(doc)
        
        # 第二阶段：智能内容填充（新增功能）
        if fill_content and content_map:
            # 使用之前提取的内容填充占位符
            filled_count = self.fill_placeholders_with_content(doc, content_map)
            print(f"✅ 填充了 {filled_count} 个占位符")
        
        doc.save(output_path)
        
        return {
            'replaced_count': replaced_count,
            'variables': list(set(variables)),
            'table_replaced': table_replaced,
            'filled_count': filled_count,  # 新增返回值
            'content_map': content_map if fill_content else {}  # 新增返回值
        }

    # ==================== 原有的辅助方法（保持不变）====================
    
    def extract_placeholders(self, text):
        """提取类似"专题名称：XXX"或"专题名称: XXX"的待填内容"""
        pattern = r'(.+?)[：:]\s*(.+?)(?=\n|$)'
        return re.findall(pattern, text or "")
    
    def _is_placeholder_token(self, text: str) -> bool:
        """判断是否为通用占位文本"""
        t = (text or "").strip()
        return bool(re.match(r"^(?:[Xx]+|_+|-{3,}|TBD|待填|待定)$", t))
    
    def _normalize_var_name(self, name: str) -> str:
        """规范化变量名"""
        s = (name or "").strip()
        patterns = [
            r"^\s*[（(]\s*[0-9一二三四五六七八九十]+\s*[）)]\s*",
            r"^\s*[0-9]+[\.、]\s*",
            r"^\s*[一二三四五六七八九十]+、\s*",
            r"^\s*[①②③④⑤⑥⑦⑧⑨⑩]\s*",
        ]
        for pat in patterns:
            s = re.sub(pat, "", s)
        s = re.sub(r"^\s*\d+(?:[\.．]\d+)*(?:[\.．])?\s*", "", s)
        return s.strip()
    
    def _get_paragraph_text(self, para: Paragraph) -> str:
        """获取段落的完整文本"""
        try:
            return "".join([r.text for r in getattr(para, "runs", [])])
        except Exception:
            return para.text or ""
    
    def _is_heading_paragraph(self, para: Paragraph) -> bool:
        """检测是否为标题段落"""
        try:
            style_name = (para.style.name or "").lower()
        except Exception:
            style_name = ""
        return (
            "heading" in style_name
            or "标题" in style_name
            or style_name.strip() == "title"
        )
    
    def _is_toc_paragraph(self, para: Paragraph) -> bool:
        """检测是否为目录段落"""
        try:
            style_name = (para.style.name or "").lower()
        except Exception:
            style_name = ""
        if ("toc" in style_name) or ("目录" in style_name):
            return True
        text = para.text or ""
        if "\t" in text:
            return True
        if re.search(r"\.{3,}\s*\d+$", text):
            return True
        return False
    
    def _get_run_spans(self, para: Paragraph):
        """返回每个run在段落中的字符范围"""
        spans = []
        try:
            runs = list(getattr(para, "runs", []))
        except Exception:
            runs = []
        pos = 0
        for r in runs:
            t = r.text or ""
            start = pos
            end = pos + len(t)
            spans.append((r, start, end, t))
            pos = end
        return spans
    
    def _replace_text_range_preserving_format(self, para: Paragraph, start: int, end: int, replacement: str):
        """替换段落中指定范围的文本，保留格式"""
        if start < 0 or end < start:
            return
        spans = self._get_run_spans(para)
        if not spans:
            para.text = (para.text or "")[:start] + replacement + (para.text or "")[end:]
            return
        
        first = None
        last = None
        for i, (_, s, e, _) in enumerate(spans):
            if e <= start:
                continue
            if s < end and first is None:
                first = i
            if s < end:
                last = i
            if e >= end:
                break
        
        if first is None:
            return
        
        first_run, first_s, first_e, first_text = spans[first]
        start_off = max(0, start - first_s)
        end_in_first = (last == first)
        end_off_in_first = min(len(first_text), end - first_s) if end_in_first else len(first_text)
        before = first_text[:start_off]
        after_first = first_text[end_off_in_first:] if end_in_first else ""
        first_run.text = before + replacement + after_first
        
        for j in range(first + 1, last + 1):
            r, s, e, t = spans[j]
            if j == last and not end_in_first:
                end_off = max(0, end - s)
                tail = t[end_off:]
                r.text = tail
            else:
                r.text = ""
    
    # ==================== 原有的替换方法（保持不变）====================
    
    def replace_placeholders(self, doc):
        """替换文档中的待填内容为变量格式"""
        replaced_count = 0
        variables = []
        
        for para in doc.paragraphs:
            if para.text.strip() == "" or self._is_toc_paragraph(para):
                continue
            
            placeholders = self.extract_placeholders(para.text)
            if not placeholders:
                continue
            
            for name, value in placeholders:
                var_name = self._normalize_var_name((name or "").strip())
                if "签名" in var_name:
                    continue
                var_format = f"{{{{{var_name}}}}}"
                full = self._get_paragraph_text(para)
                m = re.search(rf"{re.escape(name)}\s*[：:]\s*({re.escape(value)})", full)
                if not m:
                    continue
                start_val, end_val = m.span(1)
                self._replace_text_range_preserving_format(para, start_val, end_val, var_format)
                if var_name not in variables:
                    variables.append(var_name)
                replaced_count += 1
        
        for idx, table in enumerate(doc.tables):
            if idx < 2:
                continue
            for row in table.rows:
                for cell in row.cells:
                    for para in cell.paragraphs:
                        if self._is_toc_paragraph(para):
                            continue
                        placeholders = self.extract_placeholders(para.text)
                        if not placeholders:
                            continue
                        
                        for name, value in placeholders:
                            var_name = self._normalize_var_name((name or "").strip())
                            if "签名" in var_name:
                                continue
                            var_format = f"{{{{{var_name}}}}}"
                            full = self._get_paragraph_text(para)
                            m = re.search(rf"{re.escape(name)}\s*[：:]\s*({re.escape(value)})", full)
                            if not m:
                                continue
                            start_val, end_val = m.span(1)
                            self._replace_text_range_preserving_format(para, start_val, end_val, var_format)
                            if var_name not in variables:
                                variables.append(var_name)
                            replaced_count += 1
        
        return replaced_count, variables

    def process_cover_table(self, doc):
        """处理封面表格"""
        if not doc.tables:
            return 0, []
        table = doc.tables[0]
        replaced = 0
        variables = []
        for row in table.rows:
            last_title = None
            for cell in row.cells:
                for para in cell.paragraphs:
                    text = (para.text or "").strip()
                    m_inline = re.match(r"^(.+?)[：:]\s*([Xx_]+|-{3,}|TBD|待填|待定)\s*$", text)
                    if m_inline:
                        title = m_inline.group(1).strip()
                        norm_title = self._normalize_var_name(title)
                        if "签名" in norm_title:
                            last_title = norm_title
                            continue
                        placeholder = f"{{{{{norm_title}}}}}"
                        full = self._get_paragraph_text(para)
                        prefix = f"{title}："
                        token_text = m_inline.group(2)
                        combo = f"{prefix}{token_text}"
                        start_combo = full.find(combo)
                        if start_combo != -1:
                            start_val = start_combo + len(prefix)
                            end_val = start_val + len(token_text)
                            self._replace_text_range_preserving_format(para, start_val, end_val, placeholder)
                        if norm_title not in variables:
                            variables.append(norm_title)
                        replaced += 1
                        last_title = norm_title
                        continue
                    
                    m_title = re.match(r"^(.+?)[：:]\s*$", text)
                    if m_title:
                        last_title = self._normalize_var_name(m_title.group(1).strip())
                        continue
                    
                    m_space = re.match(r"^(.+?)\s+([Xx_]+|-{3,}|TBD|待填|待定)\s*$", text)
                    if m_space:
                        title = m_space.group(1).strip()
                        norm_title = self._normalize_var_name(title)
                        if "签名" in norm_title:
                            last_title = norm_title
                            continue
                        placeholder = f"{{{{{norm_title}}}}}"
                        full = self._get_paragraph_text(para)
                        m_token = re.search(r"([Xx_]+|-{3,}|TBD|待填|待定)\s*$", full)
                        if m_token:
                            start_val = m_token.start(1)
                            end_val = m_token.end(1)
                            self._replace_text_range_preserving_format(para, start_val, end_val, placeholder)
                        if norm_title not in variables:
                            variables.append(norm_title)
                        replaced += 1
                        last_title = norm_title
                        continue
                    
                    m_paren = re.match(r"^\s*([Xx_]+|-{3,}|TBD|待填|待定)\s*[\(（]\s*(.+?)\s*[\)）]\s*$", text)
                    if m_paren:
                        title = m_paren.group(2).strip()
                        if "签名" in title:
                            last_title = title
                            continue
                        placeholder = f"{{{{{title}}}}}"
                        self._replace_text_range_preserving_format(para, 0, len(text), placeholder)
                        if title not in variables:
                            variables.append(title)
                        replaced += 1
                        last_title = title
                        continue
                    
                    if last_title and self._is_placeholder_token(text) and "签名" not in last_title:
                        placeholder = f"{{{{{self._normalize_var_name(last_title)}}}}}"
                        self._replace_text_range_preserving_format(para, 0, len(text), placeholder)
                        norm_title2 = self._normalize_var_name(last_title)
                        if norm_title2 not in variables:
                            variables.append(norm_title2)
                        replaced += 1
        
        return replaced, variables

    def replace_parenthetical_inline_tokens(self, doc):
        """替换括号内联占位符"""
        token_with_paren = re.compile(r"([Xx]+|_+|-{3,}|TBD|待填|待定)\s*[（(]\s*([^）)]+?)\s*[）)]")
        replaced = 0
        variables = []
        
        def process_paragraph(para):
            nonlocal replaced, variables
            if self._is_toc_paragraph(para):
                return
            pos = 0
            while True:
                full = self._get_paragraph_text(para)
                m = token_with_paren.search(full, pos)
                if not m:
                    break
                var = self._normalize_var_name((m.group(2) or "").strip())
                if not var or "签名" in var:
                    pos = m.end(0)
                    continue
                start, end = m.span(0)
                placeholder = f"{{{{{var}}}}}"
                self._replace_text_range_preserving_format(para, start, end, placeholder)
                if var not in variables:
                    variables.append(var)
                replaced += 1
                pos = start + len(placeholder)
        
        for p in doc.paragraphs:
            process_paragraph(p)
        
        for t_idx, table in enumerate(doc.tables):
            if t_idx <= 1:
                continue
            for row in table.rows:
                for cell in row.cells:
                    for para in cell.paragraphs:
                        process_paragraph(para)
        
        return replaced, variables
    
    def replace_inline_tokens_with_context(self, doc):
        """使用上下文替换内联占位符"""
        token_re = re.compile(r"([Xx]+|_+|-{3,}|TBD|待填|待定)")
        replaced = 0
        variables = []
        last_title_key = ""
        last_heading_text = ""
        last_nonempty_para_text = ""
        table_seen = 0
        
        def process_paragraph(para):
            nonlocal replaced, variables, last_title_key, last_heading_text, last_nonempty_para_text
            if self._is_toc_paragraph(para):
                return
            full = self._get_paragraph_text(para)
            text = (full or "").strip()
            if "{{" in text:
                return
            
            m_title = re.match(r"^(.+?)[：:]\s*$", text)
            if m_title:
                last_title_key = self._normalize_var_name(m_title.group(1).strip())
            
            if self._is_heading_paragraph(para):
                last_heading_text = self._normalize_var_name(text) or last_heading_text
            
            prefer_key = None
            m_inline = re.match(r"^(.+?)[：:]\s*([Xx_]+|-{3,}|TBD|待填|待定)", text)
            if m_inline:
                prefer_key = self._normalize_var_name(m_inline.group(1).strip())
                if "签名" in prefer_key:
                    prefer_key = None
            
            if prefer_key is None:
                m_tail = re.match(r"^(.+?)([Xx_]+|-{3,}|TBD|待填|待定)\s*$", text)
                if m_tail:
                    candidate = self._normalize_var_name(m_tail.group(1).strip())
                    if candidate and "签名" not in candidate:
                        prefer_key = candidate
            
            pos = 0
            while True:
                full = self._get_paragraph_text(para)
                m = token_re.search(full, pos)
                if not m:
                    break
                start, end = m.start(1), m.end(1)
                key = prefer_key or last_title_key or last_heading_text or last_nonempty_para_text
                key = self._normalize_var_name(key)
                if not key or "签名" in key:
                    pos = end
                    continue
                placeholder = f"{{{{{key}}}}}"
                self._replace_text_range_preserving_format(para, start, end, placeholder)
                if key not in variables:
                    variables.append(key)
                replaced += 1
                pos = start + len(placeholder)
            
            if text and not self._is_placeholder_token(text):
                last_nonempty_para_text = text
                if not m_title:
                    last_title_key = ""
        
        for p in doc.paragraphs:
            process_paragraph(p)
        
        for idx, table in enumerate(doc.tables):
            table_seen += 1
            if table_seen <= 2:
                continue
            for row in table.rows:
                for cell in row.cells:
                    for para in cell.paragraphs:
                        process_paragraph(para)
        
        return replaced, variables
    
    def replace_underlined_fields(self, doc):
        """替换下划线字段"""
        replaced = 0
        variables = []
        
        def apply_on_paragraph(para):
            nonlocal replaced, variables
            if self._is_toc_paragraph(para):
                return
            try:
                runs = list(getattr(para, "runs", []))
            except Exception:
                runs = []
            if not runs:
                return
            
            spans = self._get_run_spans(para)
            under_runs = [i for i, (r, s, e, t) in enumerate(spans) if self._run_is_underlined(r) and (t or "").strip()]
            if not under_runs:
                return
            
            try:
                start_run_idx = under_runs[0]
                end_run_idx = start_run_idx
            except IndexError:
                return
            
            while (end_run_idx + 1) in under_runs:
                end_run_idx += 1
            
            start_idx = spans[start_run_idx][1]
            end_idx = spans[end_run_idx][2]
            under_text = self._get_paragraph_text(para)[start_idx:end_idx].strip()
            if not under_text:
                return
            
            var_name = re.sub(r"[：:]\s*$", "", under_text)
            var_name = self._normalize_var_name(var_name)
            if not var_name or "签名" in var_name:
                return
            
            placeholder = f"{{{{{var_name}}}}}"
            self._replace_text_range_preserving_format(para, start_idx, end_idx, placeholder)
            self._remove_underline_in_range(para, start_idx, start_idx + len(placeholder))
            if var_name not in variables:
                variables.append(var_name)
            replaced += 1
        
        for p in doc.paragraphs:
            apply_on_paragraph(p)
        
        for idx, table in enumerate(doc.tables):
            if idx <= 1:
                continue
            for row in table.rows:
                for cell in row.cells:
                    for para in cell.paragraphs:
                        apply_on_paragraph(para)
        
        return replaced, variables
    
    def _run_is_underlined(self, run) -> bool:
        """检查run是否有下划线"""
        try:
            if run.font and run.font.underline:
                return True
        except Exception:
            pass
        try:
            if getattr(run, "underline", None):
                return True
        except Exception:
            pass
        try:
            rPr = getattr(run._element, "rPr", None)
            if rPr is not None and rPr.u is not None:
                return True
        except Exception:
            pass
        return False
    
    def _remove_underline_in_range(self, para, start, end):
        """移除指定范围的下划线"""
        spans = self._get_run_spans(para)
        for r, s, e, _ in spans:
            if e > start and s < end:
                try:
                    r.font.underline = False
                except Exception:
                    pass
                try:
                    setattr(r, "underline", False)
                except Exception:
                    pass
                try:
                    rPr = getattr(r._element, "rPr", None)
                    if rPr is not None and getattr(rPr, "u", None) is not None:
                        rPr.u = None
                except Exception:
                    pass

    def rewrite_braced_placeholders_to_nearest_title(self, doc):
        """重写花括号占位符为最近的标题"""
        replaced = 0
        variables = []
        last_title_key = ""
        last_heading_text = ""
        last_nonempty_para_text = ""
        brace_open = False
        brace_block_paras = []
        
        for blk in self._iter_block_items(doc):
            if isinstance(blk, Paragraph):
                if self._is_toc_paragraph(blk):
                    continue
                text = (blk.text or "").strip()
                
                if brace_open:
                    brace_block_paras.append(blk)
                    if "}}" in text:
                        key = (last_title_key or last_nonempty_para_text or last_heading_text)
                        key = self._normalize_var_name(key)
                        if key and "签名" not in key:
                            first_para = brace_block_paras[0]
                            first_full = self._get_paragraph_text(first_para)
                            replacement = f"{{{{{key}}}}}"
                            self._replace_text_range_preserving_format(first_para, 0, len(first_full), replacement)
                            for p in brace_block_paras[1:]:
                                p_full = self._get_paragraph_text(p)
                                self._replace_text_range_preserving_format(p, 0, len(p_full), "")
                            if key not in variables:
                                variables.append(key)
                            replaced += 1
                        brace_open = False
                        brace_block_paras = []
                    continue
                
                if "{{" in text and "}}" not in text:
                    brace_open = True
                    brace_block_paras = [blk]
                    continue
                
                if text:
                    m_title = re.match(r"^(.+?)[：:]\s*$", text)
                    if m_title:
                        last_title_key = m_title.group(1).strip()
                
                if text and not re.match(r"^\{\{.+?\}\}$", text):
                    if self._is_heading_paragraph(blk):
                        last_heading_text = self._normalize_var_name(text)
                
                m_brace = re.match(r"^\{\{\s*(.+?)\s*\}\}$", text)
                if m_brace:
                    current_name = m_brace.group(1).strip()
                    m_nested = re.match(r"^\{\{\s*\{\{\s*(.+?)\s*\}\}\s*\}\}$", text)
                    if m_nested:
                        inner_raw = m_nested.group(1).strip()
                        if self._is_placeholder_token(inner_raw):
                            key = last_title_key or last_nonempty_para_text or last_heading_text
                            key = self._normalize_var_name(key)
                            target = key if key else inner_raw
                        else:
                            target = self._normalize_var_name(inner_raw)
                        replacement = f"{{{{{target}}}}}"
                        full_para = self._get_paragraph_text(blk)
                        self._replace_text_range_preserving_format(blk, 0, len(full_para), replacement)
                        if target and target not in variables and "签名" not in target:
                            variables.append(target)
                        replaced += 1
                    else:
                        if self._is_placeholder_token(current_name):
                            key = last_title_key or last_nonempty_para_text or last_heading_text
                            key = self._normalize_var_name(key)
                            if key and "签名" not in key:
                                replacement = f"{{{{{key}}}}}"
                                full_para = self._get_paragraph_text(blk)
                                self._replace_text_range_preserving_format(blk, 0, len(full_para), replacement)
                                if key not in variables:
                                    variables.append(key)
                                replaced += 1
                        else:
                            key = last_title_key or last_nonempty_para_text or last_heading_text
                            key = self._normalize_var_name(key)
                            if key and "签名" not in key and key != current_name:
                                replacement = f"{{{{{key}}}}}"
                                full_para = self._get_paragraph_text(blk)
                                self._replace_text_range_preserving_format(blk, 0, len(full_para), replacement)
                                if key not in variables:
                                    variables.append(key)
                                replaced += 1
                
                if text and not re.match(r"^\{\{.+?\}\}$", text):
                    last_nonempty_para_text = text
                    if not re.match(r"^(.+?)[：:]\s*$", text):
                        last_title_key = ""
        
        return replaced, variables
    
    def replace_xxxx_with_previous_title(self, doc):
        """将XXXX替换为上一个标题"""
        replaced = 0
        variables = []
        last_title_key = ""
        last_heading_text = ""
        last_nonempty_para_text = ""
        
        for blk in self._iter_block_items(doc):
            if isinstance(blk, Paragraph):
                if self._is_toc_paragraph(blk):
                    continue
                text = (blk.text or "").strip()
                if text:
                    last_nonempty_para_text = text
                
                m = re.match(r"^(.+?)[：:]\s*$", text)
                if m:
                    last_title_key = self._normalize_var_name(m.group(1).strip())
                    continue
                
                if self._is_heading_paragraph(blk):
                    last_heading_text = self._normalize_var_name(text or last_heading_text)
                
                if text and self._is_placeholder_token(text):
                    key = last_title_key or last_nonempty_para_text or last_heading_text
                    key_norm = self._normalize_var_name(key)
                    if key_norm and "签名" not in key_norm:
                        placeholder = f"{{{{{key_norm}}}}}"
                        full_for_xxxx = self._get_paragraph_text(blk)
                        self._replace_text_range_preserving_format(blk, 0, len(full_for_xxxx), placeholder)
                        if key_norm not in variables:
                            variables.append(key_norm)
                        replaced += 1
                        if last_title_key:
                            last_title_key = ""
        
        return replaced, variables
    
    def replace_tables_with_titles(self, doc):
        """将表格替换为标题占位符"""
        last_heading_text = ""
        last_nonempty_para_text = ""
        replaced = 0
        
        blocks = list(self._iter_block_items(doc))
        
        for blk in blocks:
            if isinstance(blk, Paragraph):
                text = (blk.text or "").strip()
                if text:
                    last_nonempty_para_text = text
                if self._is_heading_paragraph(blk):
                    last_heading_text = self._normalize_var_name(text) or last_heading_text
            elif isinstance(blk, Table):
                # 直接替换所有表格，不再保留前2个
                title = last_heading_text or last_nonempty_para_text or "表格"
                m_nested = re.match(r"^\s*\{\{\s*\{\{\s*(.+?)\s*\}\}\s*\}\}\s*$", title)
                if m_nested:
                    title = m_nested.group(1)
                else:
                    m_single = re.match(r"^\s*\{\{\s*(.+?)\s*\}\}\s*$", title)
                    if m_single:
                        title = m_single.group(1)
                placeholder = f"[[{title}]]"
                try:
                    self._replace_table_with_placeholder(blk, placeholder)
                    replaced += 1
                except Exception:
                    continue
        
        return replaced
    
    def _replace_table_with_placeholder(self, table, placeholder_text):
        """将表格替换为占位符段落"""
        tbl_elm = table._element
        parent = tbl_elm.getparent()
        idx = parent.index(tbl_elm)
        
        p = OxmlElement("w:p")
        r = OxmlElement("w:r")
        t = OxmlElement("w:t")
        t.text = placeholder_text
        r.append(t)
        p.append(r)
        parent.insert(idx, p)
        parent.remove(tbl_elm)
    
    def _iter_block_items(self, parent):
        """迭代文档块元素"""
        if isinstance(parent, _Document):
            parent_elm = parent.element.body
        elif isinstance(parent, _Cell):
            parent_elm = parent._tc
        else:
            parent_elm = parent._element
        
        for child in parent_elm.iterchildren():
            if isinstance(child, CT_P):
                yield Paragraph(child, parent)
            elif isinstance(child, CT_Tbl):
                yield Table(child, parent)
    
    def analyze_with_ai(self, doc_path):
        """使用AI分析文档"""
        doc = docx.Document(doc_path)
        full_text = []
        for para in doc.paragraphs:
            full_text.append(para.text)
        document_text = "\n".join(full_text)
        
        client = self.get_openai_client()
        response = client.chat.completions.create(
            model=settings.SF_MODEL_NAME,
            max_completion_tokens=16384,
            messages=[
                {"role": "system", "content": "你是文档分析与变量抽取助手，请进行结构化提取与变量生成。"},
                {"role": "user",
                 "content": (
                     f"文档内容： {document_text[:30000]}\n"
                     "任务要求（合并）：\n"
                     " - 提取所有标题和解释内容，包括：\n"
                     "   - 以冒号结尾的标题及其后的内容\n"
                     "   - 文档中的小标题和段落内容\n"
                     "   - 实验/试验/研究名称与详细描述\n"
                     "   - 关键人员信息（负责人、研究者、试验者等）\n"
                     "   - 时间、剂量、方案等具体信息\n"
                     " - 同时识别所有待填内容（如XXXX、XXX、X X X、____、待填/待定/TBD）。\n"
                     " - 将待填内容转写为变量：{{变量名}}，变量名取代填内容前面的词组或标题。\n"
                     " - 封面中的XXX也需要处理：若无明确标题，使用就近上方非空段落或封面字段名作为变量名。\n"
                     "输出建议：先给出结构化分析（简要），再按'原文/变量名/替换'格式列出所有变量替换项。\n"
                 )}
            ]
        )
        
        return response.choices[0].message.content
