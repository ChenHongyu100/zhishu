"""
文档处理服务
支持 Word (.docx) 和 PDF (.pdf) 文件解析
"""
import os
import logging
import docx
import pdfplumber
from PyPDF2 import PdfReader

logger = logging.getLogger('document_processor')


class DocumentService:
    """文档处理服务"""
    
    @staticmethod
    def extract_text_from_docx(file_path):
        """
        从 Word 文档提取文本
        
        Args:
            file_path: 文件路径
        
        Returns:
            str: 提取的文本
        """
        try:
            doc = docx.Document(file_path)
            paragraphs = []
            
            # 提取段落
            for para in doc.paragraphs:
                text = para.text.strip()
                if text:
                    paragraphs.append(text)
            
            # 提取表格
            for table in doc.tables:
                for row in table.rows:
                    row_text = ' | '.join([cell.text.strip() for cell in row.cells])
                    if row_text.strip():
                        paragraphs.append(row_text)
            
            return '\n'.join(paragraphs)
            
        except Exception as e:
            logger.error(f"Word 文档解析失败: {str(e)}", exc_info=True)
            raise
    
    @staticmethod
    def extract_text_from_pdf(file_path, method='pdfplumber'):
        """
        从 PDF 文档提取文本
        
        Args:
            file_path: 文件路径
            method: 解析方法 ('pdfplumber' 或 'pypdf2')
        
        Returns:
            str: 提取的文本
        """
        try:
            if method == 'pdfplumber':
                return DocumentService._extract_with_pdfplumber(file_path)
            else:
                return DocumentService._extract_with_pypdf2(file_path)
                
        except Exception as e:
            logger.error(f"PDF 文档解析失败: {str(e)}", exc_info=True)
            # 尝试备用方法
            if method == 'pdfplumber':
                logger.info("尝试使用 PyPDF2 解析...")
                return DocumentService._extract_with_pypdf2(file_path)
            raise
    
    @staticmethod
    def _extract_with_pdfplumber(file_path):
        """使用 pdfplumber 提取 PDF 文本"""
        text_parts = []
        
        with pdfplumber.open(file_path) as pdf:
            for page_num, page in enumerate(pdf.pages, 1):
                text = page.extract_text()
                if text:
                    text_parts.append(f"--- 第 {page_num} 页 ---\n{text}")
                
                # 提取表格
                tables = page.extract_tables()
                for table in tables:
                    table_text = '\n'.join([' | '.join([str(cell) if cell else '' for cell in row]) for row in table])
                    if table_text.strip():
                        text_parts.append(f"\n[表格]\n{table_text}\n")
        
        return '\n\n'.join(text_parts)
    
    @staticmethod
    def _extract_with_pypdf2(file_path):
        """使用 PyPDF2 提取 PDF 文本"""
        text_parts = []
        
        with open(file_path, 'rb') as file:
            pdf_reader = PdfReader(file)
            
            for page_num, page in enumerate(pdf_reader.pages, 1):
                text = page.extract_text()
                if text:
                    text_parts.append(f"--- 第 {page_num} 页 ---\n{text}")
        
        return '\n\n'.join(text_parts)
    
    @staticmethod
    def extract_text(file_path):
        """
        自动识别文件类型并提取文本
        
        Args:
            file_path: 文件路径
        
        Returns:
            str: 提取的文本
        """
        ext = os.path.splitext(file_path)[1].lower()
        
        if ext in ['.doc', '.docx']:
            return DocumentService.extract_text_from_docx(file_path)
        elif ext == '.pdf':
            return DocumentService.extract_text_from_pdf(file_path)
        else:
            raise ValueError(f"不支持的文件格式: {ext}")
    
    @staticmethod
    def clean_text(text):
        """
        清理文本
        
        Args:
            text: 原始文本
        
        Returns:
            str: 清理后的文本
        """
        # 去除多余空行
        lines = [line.strip() for line in text.split('\n')]
        lines = [line for line in lines if line]
        
        # 去除特殊字符
        text = '\n'.join(lines)
        
        # 去除多余空格
        import re
        text = re.sub(r'\s+', ' ', text)
        text = re.sub(r'\n\s+', '\n', text)
        
        return text
    
    @staticmethod
    def chunk_text(text, chunk_size=500, overlap=50):
        """
        文本分块
        
        Args:
            text: 原始文本
            chunk_size: 每块大小（字符数）
            overlap: 重叠大小
        
        Returns:
            list: 文本块列表
        """
        # 按段落分割
        paragraphs = text.split('\n')
        
        chunks = []
        current_chunk = ""
        
        for para in paragraphs:
            para = para.strip()
            if not para:
                continue
            
            # 如果当前块加上新段落不超过限制
            if len(current_chunk) + len(para) < chunk_size:
                current_chunk += para + "\n"
            else:
                # 保存当前块
                if current_chunk:
                    chunks.append(current_chunk.strip())
                
                # 开始新块（包含重叠部分）
                if overlap > 0 and current_chunk:
                    overlap_text = current_chunk[-overlap:]
                    current_chunk = overlap_text + para + "\n"
                else:
                    current_chunk = para + "\n"
        
        # 添加最后一块
        if current_chunk:
            chunks.append(current_chunk.strip())
        
        return chunks
    
    @staticmethod
    def create_word_document(content, output_path, title=None):
        """
        创建 Word 文档
        
        Args:
            content: 文档内容（可以是字符串或段落列表）
            output_path: 输出路径
            title: 文档标题
        
        Returns:
            str: 输出文件路径
        """
        try:
            doc = docx.Document()
            
            # 添加标题
            if title:
                doc.add_heading(title, 0)
            
            # 添加内容
            if isinstance(content, str):
                # 字符串内容，按段落分割
                paragraphs = content.split('\n')
                for para in paragraphs:
                    if para.strip():
                        doc.add_paragraph(para.strip())
            elif isinstance(content, list):
                # 列表内容
                for item in content:
                    if isinstance(item, dict):
                        # 字典格式：{'type': 'heading', 'text': '...', 'level': 1}
                        if item.get('type') == 'heading':
                            doc.add_heading(item['text'], item.get('level', 1))
                        elif item.get('type') == 'paragraph':
                            doc.add_paragraph(item['text'])
                        elif item.get('type') == 'bullet':
                            doc.add_paragraph(item['text'], style='List Bullet')
                    else:
                        # 普通字符串
                        doc.add_paragraph(str(item))
            
            # 保存文档
            doc.save(output_path)
            logger.info(f"Word 文档创建成功: {output_path}")
            
            return output_path
            
        except Exception as e:
            logger.error(f"创建 Word 文档失败: {str(e)}", exc_info=True)
            raise
    
    @staticmethod
    def get_file_info(file_path):
        """
        获取文件信息
        
        Args:
            file_path: 文件路径
        
        Returns:
            dict: 文件信息
        """
        import os
        from datetime import datetime
        
        stat = os.stat(file_path)
        
        return {
            'filename': os.path.basename(file_path),
            'size': stat.st_size,
            'size_mb': round(stat.st_size / (1024 * 1024), 2),
            'created_time': datetime.fromtimestamp(stat.st_ctime).isoformat(),
            'modified_time': datetime.fromtimestamp(stat.st_mtime).isoformat(),
            'extension': os.path.splitext(file_path)[1].lower()
        }
