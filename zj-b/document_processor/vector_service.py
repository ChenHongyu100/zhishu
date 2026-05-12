"""
向量数据库服务 - ChromaDB
"""
import os
import logging
import chromadb
from chromadb.config import Settings
from django.conf import settings
from sentence_transformers import SentenceTransformer
import docx

logger = logging.getLogger('document_processor')

from .bm25_index import get_bm25_index, save_bm25_index

class VectorDatabaseService:
    """ChromaDB 向量数据库服务"""
    
    def __init__(self):
        """初始化 ChromaDB 客户端和嵌入模型"""
        self.chroma_path = os.path.join(settings.BASE_DIR, 'chroma_db')
        os.makedirs(self.chroma_path, exist_ok=True)
        
        # 初始化 ChromaDB 客户端（使用默认嵌入函数）
        self.client = chromadb.PersistentClient(
            path=self.chroma_path,
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )
        
        # 初始化嵌入模型
        self.embedding_model = None
        self.use_custom_embedding = False
        
        # 直接使用 ChromaDB 默认嵌入函数，不尝试加载外部模型
        # 这样可以避免网络连接问题
        logger.info("使用 ChromaDB 内置嵌入函数（无需下载模型）")
        
        # 如果需要使用自定义模型，可以取消下面的注释
        # try:
        #     from sentence_transformers import SentenceTransformer
        #     self.embedding_model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
        #     self.use_custom_embedding = True
        #     logger.info("成功加载自定义嵌入模型")
        # except Exception as e:
        #     logger.warning(f"加载自定义模型失败: {str(e)}")
        #     logger.info("使用 ChromaDB 默认嵌入函数")
    
    def get_or_create_collection(self, collection_name):
        """获取或创建集合"""
        try:
            collection = self.client.get_collection(name=collection_name)
            logger.info(f"获取已存在的集合: {collection_name}")
        except Exception:
            collection = self.client.create_collection(
                name=collection_name,
                metadata={"description": f"知识库: {collection_name}"}
            )
            logger.info(f"创建新集合: {collection_name}")
        return collection
    
    def delete_collection(self, collection_name):
        """删除集合"""
        try:
            self.client.delete_collection(name=collection_name)
            logger.info(f"删除集合: {collection_name}")
            return True
        except Exception as e:
            logger.error(f"删除集合失败: {str(e)}")
            return False
    
    def list_collections(self):
        """列出所有集合"""
        try:
            collections = self.client.list_collections()
            return [col.name for col in collections]
        except Exception as e:
            logger.error(f"列出集合失败: {str(e)}")
            return []
    
    def extract_text_from_docx(self, file_path):
        """从 docx 文件提取文本"""
        try:
            doc = docx.Document(file_path)
            paragraphs = []
            for para in doc.paragraphs:
                text = para.text.strip()
                if text:
                    paragraphs.append(text)
            
            # 提取表格内容
            for table in doc.tables:
                for row in table.rows:
                    row_text = ' | '.join([cell.text.strip() for cell in row.cells])
                    if row_text.strip():
                        paragraphs.append(row_text)
            
            return paragraphs
        except Exception as e:
            logger.error(f"提取文档文本失败: {str(e)}")
            return []
    
    def chunk_text(self, paragraphs, chunk_size=800, overlap=100):
        """将文本分块 - 增加块大小以保持更多上下文"""
        chunks = []
        current_chunk = ""
        
        for para in paragraphs:
            if len(current_chunk) + len(para) < chunk_size:
                current_chunk += para + "\n"
            else:
                if current_chunk:
                    chunks.append(current_chunk.strip())
                current_chunk = para + "\n"
        
        if current_chunk:
            chunks.append(current_chunk.strip())
        
        return chunks
    
    def add_document(self, collection_name, document_id, file_path, metadata=None):
        """添加文档到向量数据库"""
        try:
            logger.info(f"开始处理文档: {document_id}, 文件: {file_path}")
            collection = self.get_or_create_collection(collection_name)
            
            # 提取文本
            logger.info(f"正在提取文档文本...")
            paragraphs = self.extract_text_from_docx(file_path)
            if not paragraphs:
                logger.warning(f"文档无有效内容: {file_path}")
                return False
            
            logger.info(f"提取到 {len(paragraphs)} 个段落")
            
            # 分块
            logger.info(f"正在分块文档...")
            chunks = self.chunk_text(paragraphs)
            logger.info(f"文档分块数量: {len(chunks)}")
            
            # 准备元数据
            chunk_metadata = []
            for i, chunk in enumerate(chunks):
                meta = {
                    "document_id": str(document_id),
                    "chunk_index": i,
                    "chunk_total": len(chunks),
                    **(metadata or {})
                }
                chunk_metadata.append(meta)
            
            # 生成唯一 ID
            ids = [f"{document_id}_chunk_{i}" for i in range(len(chunks))]
            
            # 添加到集合
            logger.info(f"正在向量化并存储文档（共 {len(chunks)} 个分块）...")
            if self.use_custom_embedding and self.embedding_model:
                # 使用自定义嵌入模型
                logger.info("使用自定义嵌入模型进行向量化...")
                embeddings = self.embedding_model.encode(chunks).tolist()
                collection.add(
                    embeddings=embeddings,
                    documents=chunks,
                    metadatas=chunk_metadata,
                    ids=ids
                )
            else:
                # 使用 ChromaDB 默认嵌入（不需要提供 embeddings）
                logger.info("使用 ChromaDB 默认嵌入进行向量化...")
                collection.add(
                    documents=chunks,
                    metadatas=chunk_metadata,
                    ids=ids
                )

            # 更新 BM25 索引（用于混合检索）
            try:
                bm25_docs = []
                for chunk_id, chunk, meta in zip(ids, chunks, chunk_metadata):
                    bm25_docs.append({"id": chunk_id, "content": chunk, "metadata": meta})
                bm25_index = get_bm25_index(collection_name)
                bm25_index.add_documents(bm25_docs)
                save_bm25_index(collection_name)
            except Exception as e:
                logger.warning(f"BM25 索引更新失败: {str(e)}")

            logger.info(f"✓ 文档添加成功: {document_id}, 分块数: {len(chunks)}")
            return True
            
        except Exception as e:
            logger.error(f"✗ 添加文档失败: {str(e)}", exc_info=True)
            return False
    
    def delete_document(self, collection_name, document_id):
        """从向量数据库删除文档"""
        try:
            collection = self.get_or_create_collection(collection_name)
            
            # 查询该文档的所有分块
            results = collection.get(
                where={"document_id": str(document_id)}
            )
            
            if results and results['ids']:
                # 更新 BM25 索引
                try:
                    bm25_index = get_bm25_index(collection_name)
                    bm25_index.remove_ids(results['ids'])
                    save_bm25_index(collection_name)
                except Exception as e:
                    logger.warning(f"BM25 索引删除失败: {str(e)}")

                collection.delete(ids=results['ids'])
                logger.info(f"删除文档: {document_id}, 分块数: {len(results['ids'])}")
                return True
            else:
                logger.warning(f"未找到文档: {document_id}")
                return False
                
        except Exception as e:
            logger.error(f"删除文档失败: {str(e)}")
            return False
    
    def search(self, collection_name, query, top_k=5, filter_metadata=None):
        """向量搜索"""
        try:
            collection = self.get_or_create_collection(collection_name)
            
            # 执行搜索
            if self.use_custom_embedding and self.embedding_model:
                # 使用自定义嵌入模型
                query_embedding = self.embedding_model.encode([query]).tolist()
                results = collection.query(
                    query_embeddings=query_embedding,
                    n_results=top_k,
                    where=filter_metadata
                )
            else:
                # 使用 ChromaDB 默认嵌入（直接传入文本）
                results = collection.query(
                    query_texts=[query],
                    n_results=top_k,
                    where=filter_metadata
                )
            
            # 格式化结果
            search_results = []
            if results and results['documents']:
                for i in range(len(results['documents'][0])):
                    distance = results['distances'][0][i] if 'distances' in results else 0
                    # 将距离转换为相似度分数 (距离越小，相似度越高)
                    score = 1.0 / (1.0 + distance) if distance is not None else 0.5
                    
                    search_results.append({
                        'id': results['ids'][0][i],
                        'text': results['documents'][0][i],  # 使用 'text' 键而不是 'document'
                        'metadata': results['metadatas'][0][i],
                        'distance': distance,
                        'score': score
                    })
            
            logger.info(f"搜索完成: 查询='{query}', 结果数={len(search_results)}")
            return search_results
            
        except Exception as e:
            logger.error(f"搜索失败: {str(e)}", exc_info=True)
            return []

    def hybrid_search(self, collection_name, query, top_k=5, filter_metadata=None, rrf_k=60):
        """混合检索：向量检索 + BM25（RRF 融合）"""
        vector_results = self.search(collection_name, query, top_k=max(1, int(top_k)) * 2, filter_metadata=filter_metadata)

        bm25_results = []
        try:
            # 如果 BM25 索引为空，尝试从 Chroma 集合懒加载构建一次
            bm25_index = get_bm25_index(collection_name)
            if not bm25_index.documents:
                collection = self.get_or_create_collection(collection_name)
                raw = collection.get(where=filter_metadata)
                if raw and raw.get('ids') and raw.get('documents') and raw.get('metadatas'):
                    docs = []
                    for doc_id, content, meta in zip(raw['ids'], raw['documents'], raw['metadatas']):
                        docs.append({"id": doc_id, "content": content or "", "metadata": meta or {}})
                    bm25_index.add_documents(docs)
                    save_bm25_index(collection_name)

            bm25_hits = bm25_index.search(query, top_k=max(1, int(top_k)) * 2)
            for hit in bm25_hits:
                bm25_results.append({
                    'id': hit.get('id'),
                    'text': hit.get('content', ''),
                    'metadata': hit.get('metadata', {}),
                    'distance': None,
                    'score': hit.get('score', 0.0),
                })
        except Exception as e:
            logger.warning(f"BM25 搜索失败: {str(e)}")

        def rrf_fuse(a, b, k):
            scores = {}
            for rank, item in enumerate(a):
                doc_id = item.get('id')
                if not doc_id:
                    continue
                scores.setdefault(doc_id, {'rrf': 0.0, 'best': item})
                scores[doc_id]['rrf'] += 1.0 / (k + rank + 1)
            for rank, item in enumerate(b):
                doc_id = item.get('id')
                if not doc_id:
                    continue
                scores.setdefault(doc_id, {'rrf': 0.0, 'best': item})
                scores[doc_id]['rrf'] += 1.0 / (k + rank + 1)
            ordered = sorted(scores.items(), key=lambda kv: kv[1]['rrf'], reverse=True)
            results = []
            for doc_id, payload in ordered[: max(1, int(top_k))]:
                merged = dict(payload['best'])
                merged['rrf_score'] = payload['rrf']
                results.append(merged)
            return results

        return rrf_fuse(vector_results, bm25_results, rrf_k)
    
    def get_collection_stats(self, collection_name):
        """获取集合统计信息"""
        try:
            collection = self.get_or_create_collection(collection_name)
            count = collection.count()
            return {
                'name': collection_name,
                'count': count,
                'metadata': collection.metadata
            }
        except Exception as e:
            logger.error(f"获取集合统计失败: {str(e)}")
            return None
    
    def rag_query(self, collection_name, query, top_k=3):
        """RAG 查询 - 检索增强生成"""
        try:
            # 混合检索（向量 + BM25）
            search_results = self.hybrid_search(collection_name, query, top_k=top_k)
            
            if not search_results:
                return {
                    'context': '',
                    'sources': [],
                    'message': '未找到相关内容'
                }
            
            # 构建上下文
            context_parts = []
            sources = []
            
            for i, result in enumerate(search_results, 1):
                context_parts.append(f"[片段{i}]\n{result['text']}")  # 使用 'text' 键
                sources.append({
                    'chunk_id': result['id'],
                    'document_id': result['metadata'].get('document_id'),
                    'filename': result['metadata'].get('filename'),
                    'distance': result.get('distance'),
                    'score': result.get('score')
                })
            
            context = "\n\n".join(context_parts)
            
            return {
                'context': context,
                'sources': sources,
                'message': f'找到 {len(search_results)} 个相关片段'
            }
            
        except Exception as e:
            logger.error(f"RAG 查询失败: {str(e)}", exc_info=True)
            return {
                'context': '',
                'sources': [],
                'message': f'查询失败: {str(e)}'
            }
