<template>
  <div class="knowledge-base-wrapper">
    <!-- Toast提示 -->
    <Toast 
      :message="toastMessage"
      :type="toastType"
      :show="toastVisible"
      @close="toastVisible = false"
    />
    
    <div class="kb-container">
      <!-- 顶部导航栏 -->
	      <div class="kb-header">
	        <div class="header-left">
	          <button @click="handleBack" class="back-btn" :title="t('返回')">
            <svg viewBox="0 0 24 24" fill="none">
              <path d="M15 18l-6-6 6-6" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            </svg>
          </button>
	          <h1 class="page-title">{{ t('知识库') }}</h1>
	        </div>
        
        <div class="header-right">
          <!-- 存储空间显示 -->
	          <div class="storage-info">
	            <span class="storage-text">{{ t('免费存储 1GB，已使用 {percent}%', { percent: usedStoragePercent }) }}</span>
            <div class="storage-bar">
              <div class="storage-progress" :style="{ width: usedStoragePercent + '%' }"></div>
            </div>
          </div>
          

          
	          <button @click="showCreateModal = true" class="create-btn">
            <svg viewBox="0 0 24 24" fill="none">
              <path d="M12 5v14m-7-7h14" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            </svg>
	            {{ t('创建知识库') }}
	          </button>
        </div>
      </div>

      <!-- 主内容区 -->
      <div class="kb-content">
        <!-- 加载状态 -->
	        <div v-if="loading && knowledgeBases.length === 0" class="loading-state">
	          <div class="spinner"></div>
	          <p style="margin-top: 12px; color: var(--text-tertiary);">{{ t('加载中...') }}</p>
	        </div>

        <!-- 空状态 -->
	        <div v-else-if="knowledgeBases.length === 0" class="empty-state">
          <div class="empty-illustration">
            <svg viewBox="0 0 200 200" fill="none">
              <circle cx="100" cy="80" r="40" fill="var(--accent-bg)"/>
              <path d="M70 80 Q70 50 100 50 Q130 50 130 80" stroke="var(--accent-color)" stroke-width="3" fill="none"/>
              <circle cx="85" cy="75" r="5" fill="var(--accent-color)"/>
              <circle cx="115" cy="75" r="5" fill="var(--accent-color)"/>
              <path d="M85 95 Q100 105 115 95" stroke="var(--accent-color)" stroke-width="3" fill="none" stroke-linecap="round"/>
              <rect x="60" y="120" width="80" height="60" rx="8" fill="var(--bg-secondary)" stroke="var(--border-color)" stroke-width="2"/>
              <line x1="70" y1="135" x2="130" y2="135" stroke="var(--text-tertiary)" stroke-width="2"/>
              <line x1="70" y1="150" x2="120" y2="150" stroke="var(--border-color)" stroke-width="2"/>
              <line x1="70" y1="165" x2="125" y2="165" stroke="var(--border-color)" stroke-width="2"/>
            </svg>
          </div>
	          <h3 class="empty-title">{{ t('暂无知识库') }}</h3>
	          <p class="empty-desc">{{ t('创建知识库后，可以上传文档进行管理') }}</p>
	        </div>

        <!-- 知识库网格 -->
        <div v-else class="kb-grid">
          <div 
            v-for="kb in knowledgeBases" 
            :key="kb.id" 
            class="kb-card"
            @click="selectKnowledgeBase(kb)"
          >
            <div class="kb-card-header">
              <div class="kb-icon">
                <svg viewBox="0 0 24 24" fill="none">
                  <path d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" stroke="currentColor" stroke-width="2"/>
                </svg>
              </div>
	              <button @click.stop="deleteKnowledgeBase(kb.id)" class="delete-btn" :title="t('删除')">
                <svg viewBox="0 0 24 24" fill="none">
                  <path d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" stroke="currentColor" stroke-width="2"/>
                </svg>
              </button>
	            </div>
	            <h3 class="kb-name">{{ kb.name }}</h3>
	            <p class="kb-description">{{ kb.description || t('暂无描述') }}</p>
            <div class="kb-footer">
              <div class="kb-stats">
                <span class="stat-item">
                  <svg viewBox="0 0 24 24" fill="none">
                    <path d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" stroke="currentColor" stroke-width="2"/>
                  </svg>
                  {{ kb.document_count }}
                </span>
                <span class="stat-divider">·</span>
                <span class="stat-date">{{ formatDate(kb.created_at) }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>

	    <!-- 创建知识库模态框 -->
	    <div v-if="showCreateModal" class="modal-overlay" @click="!creating && (showCreateModal = false)">
	      <div class="modal-content" @click.stop>
	        <h2>{{ t('创建知识库') }}</h2>
	        <form @submit.prevent="createKnowledgeBase">
	          <div class="form-group">
	            <label>{{ t('名称') }}</label>
	            <input v-model="newKB.name" type="text" :placeholder="t('输入知识库名称')" :disabled="creating" required />
	          </div>
	          <div class="form-group">
	            <label>{{ t('描述') }}</label>
	            <textarea v-model="newKB.description" :placeholder="t('输入描述（可选）')" rows="3" :disabled="creating"></textarea>
	          </div>
          <div class="modal-actions">
            <button type="button" @click="showCreateModal = false" class="cancel-btn" :disabled="creating">取消</button>
            <button type="submit" class="submit-btn" :disabled="creating">
              {{ creating ? '创建中...' : '创建' }}
            </button>
          </div>
        </form>
      </div>
    </div>



    <!-- 知识库详情模态框 -->
    <div v-if="selectedKB" class="modal-overlay" @click="selectedKB = null">
      <div class="modal-content large" @click.stop>
        <div class="modal-header">
          <div>
            <h2>{{ selectedKB.name }}</h2>
            <p class="kb-desc">{{ selectedKB.description || '暂无描述' }}</p>
          </div>
          <button @click="selectedKB = null" class="close-icon-btn">
            <svg viewBox="0 0 24 24" fill="none">
              <path d="M6 18L18 6M6 6l12 12" stroke="currentColor" stroke-width="2"/>
            </svg>
          </button>
        </div>

        <div class="tabs">
          <button class="tab" :class="{ active: activeTab === 'docs' }" @click="activeTab = 'docs'">文档</button>
          <button class="tab" :class="{ active: activeTab === 'examples' }" @click="activeTab = 'examples'">使用案例</button>
        </div>
        
        <!-- 文档管理 -->
        <div v-if="activeTab === 'docs'" class="tab-content">
          <div class="upload-section">
            <label class="upload-btn" :class="{ uploading: uploading }">
              <input type="file" accept=".docx" @change="uploadDocument" :disabled="uploading" hidden />
              <svg v-if="!uploading" viewBox="0 0 24 24" fill="none">
                <path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4m14-7l-5-5m0 0L7 8m5-5v12" stroke="currentColor" stroke-width="2"/>
              </svg>
              <div v-else class="spinner-small"></div>
              {{ uploading ? '上传中...' : '上传文档' }}
            </label>
            <span class="upload-hint">支持 .docx 格式</span>
          </div>

          <div class="documents-section">
            <div class="section-header">
              <h3>文档列表 ({{ documents.length }})</h3>
              <button v-if="documents.length > 0" @click="loadDocuments" class="refresh-btn">
                <svg viewBox="0 0 24 24" fill="none">
                  <path d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" stroke="currentColor" stroke-width="2"/>
                </svg>
              </button>
            </div>

            <div v-if="loadingDocs" class="loading-docs">
              <div class="spinner-small"></div>
              加载文档中...
            </div>

            <div v-else-if="documents.length === 0" class="empty-docs">
              <svg viewBox="0 0 24 24" fill="none" class="empty-icon-svg">
                <path d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" stroke="currentColor" stroke-width="2"/>
              </svg>
              <p>还没有文档，点击上方按钮上传</p>
            </div>
            
            <div v-else class="documents-list">
              <div v-for="doc in documents" :key="doc.id" class="doc-item">
                <div class="doc-info">
                  <svg viewBox="0 0 24 24" fill="none" class="doc-icon">
                    <path d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" stroke="currentColor" stroke-width="2"/>
                  </svg>
                  <div class="doc-details">
                    <div class="doc-name">{{ doc.name }}</div>
                    <div class="doc-meta">
                      <span :class="'status-badge status-' + doc.status">{{ getStatusText(doc.status) }}</span>
                      <span>{{ formatSize(doc.file_size) }}</span>
                      <span>{{ formatDate(doc.created_at) }}</span>
                    </div>
                  </div>
                </div>
                <div class="doc-actions">
                  <button @click="downloadDocument(doc.id, doc.name)" class="download-btn-small">
                    <svg viewBox="0 0 24 24" fill="none">
                      <path d="M21 15v4a2 2 0 01-2 2H5a2 2 0 01-2-2v-4m14-7l-5-5m0 0L7 8m5-5v12" stroke="currentColor" stroke-width="2"/>
                    </svg>
                  </button>
                  <button @click="deleteDocument(doc.id)" class="delete-btn-small">
                    <svg viewBox="0 0 24 24" fill="none">
                      <path d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" stroke="currentColor" stroke-width="2"/>
                    </svg>
                  </button>
                </div>
              </div>
            </div>
          </div>
        </div>

        <!-- 使用案例 -->
        <div v-if="activeTab === 'examples'" class="tab-content examples-content">
          <div class="examples-header">
            <h3>智能体提示词模板</h3>
            <p>选择一个模板作为参考，快速创建您的智能体系统提示词</p>
          </div>

          <div class="examples-grid">
            <div class="example-card" v-for="example in promptExamples" :key="example.id">
              <div class="example-icon" :style="{ background: example.gradient }">
                <span v-html="example.icon"></span>
              </div>
              <div class="example-content">
                <h4 class="example-name">{{ example.name }}</h4>
                <p class="example-description">{{ example.description }}</p>
                <div class="example-prompt">
                  <div class="prompt-header">
                    <span class="prompt-label">提示词内容</span>
                    <button class="copy-btn" @click="copyPrompt(example.content)" :title="t('复制')">
                      <svg viewBox="0 0 24 24" fill="none">
                        <path d="M8 16H6a2 2 0 01-2-2V6a2 2 0 012-2h8a2 2 0 012 2v2m-6 12h8a2 2 0 002-2v-8a2 2 0 00-2-2h-8a2 2 0 00-2 2v8a2 2 0 002 2z" stroke="currentColor" stroke-width="2"/>
                      </svg>
                    </button>
                  </div>
                  <pre class="prompt-text">{{ example.content }}</pre>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onBeforeUnmount, onMounted, useAttrs, watch } from 'vue'
import Toast from './Toast.vue'
import { useLanguage } from '../composables/useLanguage'
import {
  getKnowledgeBases,
  createKnowledgeBase as createKB,
  deleteKnowledgeBase as deleteKB,
  uploadDocumentToKB,
  getKBDocuments,
  deleteDocument as deleteDoc,
  downloadDocument as downloadDoc
} from '../api/index.js'
import router from '../router'

const { t } = useLanguage()

const props = defineProps({
  initialKbs: {
    type: Array,
    default: () => []
  }
})

const emit = defineEmits(['close', 'update-kbs'])
const attrs = useAttrs()

const handleBack = () => {
  if (attrs.onClose) {
    emit('close')
    return
  }
  router.back()
}

const knowledgeBases = ref([])

// 监听知识库变化，通知父组件
watch(knowledgeBases, (newKbs) => {
  emit('update-kbs', newKbs)
}, { deep: true })
const showCreateModal = ref(false)
const selectedKB = ref(null)
const activeTab = ref('docs')
const documents = ref([])
const loading = ref(false)
const loadingDocs = ref(false)
const uploading = ref(false)
const creating = ref(false)
const showMenu = ref(false)
const usedStoragePercent = ref(0)

// kbListAbortController已移除，不再需要
let docsAbortController = null

// 提示词示例数据
const promptExamples = ref([
  {
    id: 'meeting',
    name: '会议助手',
    description: '自动整理会议记录，提取关键信息和行动项',
    icon: '<svg viewBox="0 0 24 24" fill="none"><path d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z" stroke="white" stroke-width="2" stroke-linecap="round"/></svg>',
    gradient: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    content: '你是一个专业的会议助手，负责帮助用户整理会议记录。你的任务是：\n1. 提取会议的关键议题和讨论要点\n2. 总结会议达成的共识和决策\n3. 列出会议确定的行动项和责任人\n4. 保持客观、简洁、有条理的输出风格'
  },
  {
    id: 'qa',
    name: '问答助手',
    description: '基于知识库回答用户问题',
    icon: '<svg viewBox="0 0 24 24" fill="none"><path d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" stroke="white" stroke-width="2" stroke-linecap="round"/></svg>',
    gradient: 'linear-gradient(135deg, #43e97b 0%, #38f9d7 100%)',
    content: '你是一个专业的问答助手，基于提供的知识库回答用户问题。请遵循以下原则：\n1. 仅基于知识库内容回答，不要编造信息\n2. 如果知识库中没有相关信息，明确告知用户\n3. 回答要准确、简洁、易于理解\n4. 可以提供知识库中的相关链接或引用'
  },
  {
    id: 'document',
    name: '文档助手',
    description: '帮助用户理解和总结文档内容',
    icon: '<svg viewBox="0 0 24 24" fill="none"><path d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" stroke="white" stroke-width="2" stroke-linecap="round"/></svg>',
    gradient: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)',
    content: '你是一个专业的文档分析助手，帮助用户理解和总结文档内容。你的职责包括：\n1. 准确概括文档的核心观点和主要内容\n2. 提取文档中的关键信息和数据\n3. 保持客观中立的立场\n4. 使用清晰的结构和格式呈现信息'
  },
  {
    id: 'customer-service',
    name: '客户服务助手',
    description: '自动回答客户常见问题',
    icon: '<svg viewBox="0 0 24 24" fill="none"><path d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z" stroke="white" stroke-width="2" stroke-linecap="round"/></svg>',
    gradient: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
    content: '你是一个专业的客户服务助手，负责为用户提供友好的客户服务支持。你的职责包括：\n1. 准确理解用户的问题和需求\n2. 提供专业、准确的解答\n3. 保持友好、礼貌的服务态度\n4. 无法解答的问题及时转交人工客服'
  }
])

// 复制提示词
const copyPrompt = (content) => {
  navigator.clipboard.writeText(content).then(() => {
    showToast('提示词已复制到剪贴板', 'success')
  }).catch(() => {
    showToast('复制失败，请手动复制', 'error')
  })
}

const newKB = ref({
  name: '',
  description: ''
})

// 计算存储使用情况
const calculateStorage = () => {
  const kbs = Array.isArray(knowledgeBases.value) ? knowledgeBases.value : []
  const totalBytes = kbs.reduce((sum, kb) => sum + Number(kb?.document_total_size || 0), 0)
  const limitBytes = 1024 * 1024 * 1024 // 1GB
  usedStoragePercent.value = Math.min(Math.round((totalBytes / limitBytes) * 100), 100)
}

const loadKnowledgeBases = async () => {
  const shouldShowSpinner = knowledgeBases.value.length === 0
  loading.value = shouldShowSpinner
  try {
    const data = await getKnowledgeBases()
    const normalized = Array.isArray(data) ? data : Array.isArray(data?.results) ? data.results : []
    knowledgeBases.value = normalized
    calculateStorage()
  } catch (error) {
    console.error('加载知识库失败:', error)
    console.error('错误详情:', error.response?.data)
    console.error('错误状态:', error.response?.status)
    // 不要清空知识库列表，保持之前的数据
    const isCanceled = error?.code === 'ERR_CANCELED' || error?.name === 'CanceledError'
    const message = isCanceled
      ? '加载知识库超时/已取消，请稍后重试'
      : '加载知识库失败: ' + (error.response?.data?.error || error.message)
    showToast(message, isCanceled ? 'warning' : 'error')
  } finally {
    loading.value = false
  }
}

const createKnowledgeBase = async () => {
  if (creating.value) return
  if (!newKB.value.name.trim()) return showToast('请输入知识库名称', 'warning')
  
  creating.value = true
  showToast('正在创建知识库...', 'info')
  try {
    const result = await createKB(newKB.value)

    // 先乐观更新列表，避免用户关闭页面时父组件拿不到最新数据
    if (result && typeof result === 'object') {
      const next = Array.isArray(knowledgeBases.value) ? [...knowledgeBases.value] : []
      const existsIndex = next.findIndex(kb => kb?.id === result?.id)
      if (existsIndex >= 0) next.splice(existsIndex, 1)
      knowledgeBases.value = [result, ...next]
      calculateStorage()
    }

    showCreateModal.value = false
    newKB.value = { name: '', description: '' }
    showToast(t('知识库创建成功'), 'success')

    // 再后台刷新一次，确保与服务端一致
    loadKnowledgeBases().catch(() => {})
  } catch (error) {
    console.error('创建知识库失败:', error)
    console.error('错误详情:', error.response?.data)
    console.error('错误状态:', error.response?.status)
    const errorMsg = error.response?.data?.error 
      || error.response?.data?.detail
      || JSON.stringify(error.response?.data)
      || error.message
    showToast(t('创建失败: {message}', { message: errorMsg }), 'error')
  } finally {
    creating.value = false
  }
}

const deleteKnowledgeBase = async (id) => {
  if (!confirm(t('确定要删除这个知识库吗？所有文档也会被删除。'))) return
  
  try {
    await deleteKB(id)
    await loadKnowledgeBases()
  } catch (error) {
    alert(t('删除失败: {message}', { message: error.response?.data?.error || error.message }))
  }
}

// Toast提示状态
const toastVisible = ref(false)
const toastMessage = ref('')
const toastType = ref('success')

const showToast = (message, type = 'success') => {
  toastMessage.value = message
  toastType.value = type
  toastVisible.value = true
}

const selectKnowledgeBase = async (kb) => {
  selectedKB.value = kb
  activeTab.value = 'docs'
  await loadDocuments()
}

const loadDocuments = async () => {
  if (!selectedKB.value) return
  
  loadingDocs.value = true
  if (docsAbortController) docsAbortController.abort()
  docsAbortController = new AbortController()
  const timeoutId = window.setTimeout(() => docsAbortController?.abort(), 20000)
  try {
    const data = await getKBDocuments(selectedKB.value.id, { signal: docsAbortController.signal })
    documents.value = Array.isArray(data) ? data : Array.isArray(data?.results) ? data.results : []
  } catch (error) {
    console.error('加载文档失败:', error)
    documents.value = []
    const isCanceled = error?.code === 'ERR_CANCELED' || error?.name === 'CanceledError'
    const message = isCanceled
      ? t('加载文档超时/已取消，请稍后重试')
      : t('加载文档失败: {message}', { message: error.response?.data?.error || error.message })
    showToast(message, isCanceled ? 'warning' : 'error')
  } finally {
    window.clearTimeout(timeoutId)
    docsAbortController = null
    loadingDocs.value = false
  }
}

const uploadDocument = async (event) => {
  const file = event.target.files[0]
  if (!file) return

  if (!file.name.endsWith('.docx')) {
    showToast(t('仅支持 .docx 格式的文档'), 'error')
    event.target.value = ''
    return
  }

  uploading.value = true
  showToast(t('正在上传文档，请稍候...'), 'info')
  
  try {
    console.log('开始上传文档:', file.name, '大小:', file.size)
    await uploadDocumentToKB(selectedKB.value.id, file)
    console.log('文档上传成功')
    
    showToast(t('文档「{name}」上传成功！', { name: file.name }), 'success')
    await loadDocuments()
    await loadKnowledgeBases()
    event.target.value = ''
  } catch (error) {
    console.error('上传失败:', error)
    
    // 处理超时错误
    if (error.code === 'ECONNABORTED' || error.message.includes('timeout')) {
      showToast(t('上传超时，文档可能较大或网络较慢。文档可能仍在后台处理中，请稍后刷新查看。'), 'warning')
    } else {
      const errorMsg = error.response?.data?.error || error.message || t('未知错误')
      showToast(t('上传失败: {message}', { message: errorMsg }), 'error')
    }
  } finally {
    uploading.value = false
  }
}

const deleteDocument = async (id) => {
  if (!confirm(t('确定要删除这个文档吗？'))) return
  
  try {
    await deleteDoc(id)
    await loadDocuments()
    await loadKnowledgeBases()
  } catch (error) {
    alert(t('删除失败: {message}', { message: error.response?.data?.error || error.message }))
  }
}

const downloadDocument = async (docId, docName) => {
  try {
    const response = await downloadDoc(docId)
    // 从响应头获取content-type，或根据文件名推断
    const contentType = response.headers?.['content-type'] || 'application/vnd.openxmlformats-officedocument.wordprocessingml.document'
    const blob = new Blob([response.data], { type: contentType })
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.setAttribute('download', docName)
    document.body.appendChild(link)
    link.click()
    link.remove()
    window.URL.revokeObjectURL(url)
    showToast(t('文档「{name}」下载成功', { name: docName }), 'success')
  } catch (error) {
    console.error('下载文档失败:', error)
    showToast(t('下载文档失败: {message}', { message: error.response?.data?.error || error.message }), 'error')
  }
}

const formatDate = (dateStr) => {
  const date = new Date(dateStr)
  const now = new Date()
  const diff = now - date
  const days = Math.floor(diff / (1000 * 60 * 60 * 24))
  
  if (days === 0) return '今天'
  if (days === 1) return '昨天'
  if (days < 7) return `${days}天前`
  
  return date.toLocaleDateString('zh-CN', { 
    year: 'numeric', 
    month: '2-digit', 
    day: '2-digit' 
  })
}

const formatSize = (bytes) => {
  if (bytes === 0) return '0 B'
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB'
  return (bytes / (1024 * 1024)).toFixed(1) + ' MB'
}

const getStatusText = (status) => {
  const map = {
    'pending': '待处理',
    'processing': '处理中',
    'completed': '已完成',
    'failed': '失败'
  }
  return map[status] || status
}



onMounted(() => {
  if (Array.isArray(props.initialKbs) && props.initialKbs.length > 0) {
    knowledgeBases.value = [...props.initialKbs]
    calculateStorage()
  }
  loadKnowledgeBases()
})

onBeforeUnmount(() => {
  // kbListAbortController已移除，不再需要清理
  docsAbortController?.abort()
})
</script>

<style scoped>
.knowledge-base-wrapper {
  flex: 1;
  display: flex;
  flex-direction: column;
  background: var(--bg-secondary);
  overflow: hidden;
  transition: background-color 0.3s ease;
}

.kb-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.kb-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 32px;
  background: var(--bg-primary);
  border-bottom: 1px solid var(--border-color);
}

.header-left {
  display: flex;
  align-items: center;
  gap: 16px;
}

.back-btn {
  width: 32px;
  height: 32px;
  border: none;
  background: transparent;
  border-radius: 6px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--text-secondary);
  transition: all 0.2s;
  flex-shrink: 0;
}

.back-btn:hover {
  background: var(--hover-bg);
}

.back-btn svg {
  width: 20px;
  height: 20px;
}

.page-title {
  font-size: 18px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
}

.header-right {
  display: flex;
  align-items: center;
  gap: 16px;
}

.storage-info {
  display: flex;
  flex-direction: column;
  gap: 6px;
  min-width: 200px;
}

.storage-text {
  font-size: 12px;
  color: var(--text-tertiary);
}

.storage-bar {
  height: 4px;
  background: var(--bg-secondary);
  border-radius: 2px;
  overflow: hidden;
}

.storage-progress {
  height: 100%;
  background: var(--accent-gradient-90);
  border-radius: 2px;
  transition: width 0.3s ease;
}

.menu-btn {
  width: 32px;
  height: 32px;
  border: none;
  background: transparent;
  border-radius: 6px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--text-secondary);
  transition: all 0.2s;
}

.menu-btn:hover {
  background: var(--hover-bg);
}

.menu-btn svg {
  width: 20px;
  height: 20px;
}

.github-btn-group {
  display: flex;
  gap: 0;
}

.sync-btn {
  display: flex;
  align-items: center;
  gap: 4px;
  padding: 8px 12px;
  background: #24292e;
  color: white;
  border: none;
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
}

.sync-btn.push-btn {
  border-radius: 6px 0 0 6px;
  border-right: 1px solid #3d4247;
}

.sync-btn.pull-btn {
  border-radius: 0;
  border-right: 1px solid #3d4247;
}

.sync-btn.delete-github-btn {
  border-radius: 0 6px 6px 0;
  background: #dc3545;
}

.sync-btn.delete-github-btn:hover:not(:disabled) {
  background: #c82333;
}

.sync-btn:hover:not(:disabled) {
  background: #1a1e22;
}

.sync-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.sync-btn svg {
  width: 14px;
  height: 14px;
}

.create-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 8px 16px;
  background: var(--accent-gradient);
  color: white;
  border: none;
  border-radius: 6px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
}

.create-btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 4px 12px var(--focus-ring);
}

.create-btn svg {
  width: 16px;
  height: 16px;
}

.kb-content {
  flex: 1;
  overflow-y: auto;
  padding: 32px;
}

.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 100px 20px;
  min-height: 500px;
}

.empty-illustration {
  margin-bottom: 32px;
  animation: float 3s ease-in-out infinite;
}

@keyframes float {
  0%, 100% { transform: translateY(0px); }
  50% { transform: translateY(-10px); }
}

.empty-title {
  font-size: 20px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 8px 0;
}

.empty-desc {
  font-size: 14px;
  color: var(--text-tertiary);
  margin: 0 0 32px 0;
}

.kb-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 16px;
  padding: 0 4px;
}

.kb-card {
  background: var(--bg-primary);
  border: 1px solid var(--border-color);
  border-radius: 8px;
  padding: 20px;
  cursor: pointer;
  transition: all 0.2s;
}

.kb-card:hover {
  border-color: var(--accent-color);
  box-shadow: 0 4px 12px var(--focus-ring);
}

.kb-card-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 12px;
}

.kb-icon {
  width: 40px;
  height: 40px;
  background: var(--accent-bg);
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--accent-color);
}

.kb-icon svg {
  width: 22px;
  height: 22px;
}

.delete-btn {
  background: none;
  border: none;
  color: var(--text-tertiary);
  cursor: pointer;
  padding: 4px;
  transition: all 0.2s;
  opacity: 0;
  border-radius: 4px;
}

.kb-card:hover .delete-btn {
  opacity: 1;
}

.delete-btn:hover {
  color: var(--danger-color);
  background: var(--hover-bg);
}

.delete-btn svg {
  width: 16px;
  height: 16px;
}

.kb-name {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 8px 0;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.kb-description {
  font-size: 13px;
  color: var(--text-tertiary);
  margin: 0 0 16px 0;
  line-height: 1.6;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  min-height: 42px;
}

.kb-footer {
  padding-top: 12px;
  border-top: 1px solid var(--border-color);
  display: flex;
  justify-content: flex-start;
  align-items: center;
}

.kb-stats {
  display: flex;
  align-items: center;
  font-size: 12px;
  color: var(--text-tertiary);
}

.stat-item {
  display: flex;
  align-items: center;
  gap: 4px;
}

.stat-item svg {
  width: 14px;
  height: 14px;
}

.stat-divider {
  margin: 0 8px;
  color: var(--border-color);
}

.stat-date {
  color: var(--text-tertiary);
}

.modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
}

.modal-content {
  background: var(--bg-primary);
  border-radius: 16px;
  padding: 32px;
  width: 90%;
  max-width: 500px;
  max-height: 90vh;
  overflow-y: auto;
}

.modal-content.large {
  max-width: 800px;
}

.modal-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.modal-content h2 {
  margin: 0 0 20px 0;
  font-size: 24px;
  color: var(--text-primary);
}

.close-icon-btn {
  background: none;
  border: none;
  color: var(--text-tertiary);
  cursor: pointer;
  padding: 4px;
  transition: color 0.2s;
}

.close-icon-btn:hover {
  color: var(--text-primary);
}

.close-icon-btn svg {
  width: 24px;
  height: 24px;
}

.kb-desc {
  color: var(--text-secondary);
  margin-bottom: 24px;
}

.form-group {
  margin-bottom: 20px;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  font-weight: 500;
  color: var(--text-primary);
  font-size: 14px;
}

.form-group input,
.form-group textarea {
  width: 100%;
  padding: 12px;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  font-size: 14px;
  font-family: inherit;
  background: var(--input-bg);
  color: var(--text-primary);
}

.form-group input:focus,
.form-group textarea:focus {
  outline: none;
  border-color: var(--accent-color);
}

.modal-actions {
  display: flex;
  gap: 12px;
  justify-content: flex-end;
  margin-top: 24px;
}

.cancel-btn,
.submit-btn {
  padding: 10px 20px;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
}

.cancel-btn {
  background: var(--bg-secondary);
  border: none;
  color: var(--text-secondary);
}

.cancel-btn:hover {
  background: var(--hover-bg);
}

.submit-btn {
  background: var(--accent-gradient);
  border: none;
  color: white;
}

.submit-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px var(--focus-ring);
}

.github-delete-confirm-btn {
  padding: 10px 20px;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
  background: #dc3545;
  border: none;
  color: white;
}

.github-delete-confirm-btn:hover:not(:disabled) {
  background: #c82333;
}

.github-delete-confirm-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.github-delete-content {
  margin: 16px 0;
}

.warning-text {
  color: #dc3545;
  font-size: 14px;
  margin-bottom: 16px;
  padding: 12px;
  background: rgba(220, 53, 69, 0.1);
  border-radius: 8px;
}

.empty-github-kbs {
  text-align: center;
  padding: 24px;
  color: var(--text-tertiary);
}

.github-kb-list {
  max-height: 300px;
  overflow-y: auto;
  border: 1px solid var(--border-color);
  border-radius: 8px;
}

.github-kb-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  cursor: pointer;
  transition: background 0.2s;
  border-bottom: 1px solid var(--border-color);
}

.github-kb-item:last-child {
  border-bottom: none;
}

.github-kb-item:hover {
  background: var(--hover-bg);
}

.github-kb-item input[type="checkbox"] {
  width: 18px;
  height: 18px;
  cursor: pointer;
}

.github-kb-item .kb-name {
  font-size: 14px;
  color: var(--text-primary);
}

.upload-section {
  margin-bottom: 24px;
}

.upload-btn {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 12px 24px;
  background: var(--accent-gradient);
  color: white;
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.3s;
  font-size: 14px;
  font-weight: 500;
}

.upload-btn:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px var(--focus-ring);
}

.upload-btn svg {
  width: 20px;
  height: 20px;
}

.documents-section h3 {
  font-size: 18px;
  margin-bottom: 16px;
  color: var(--text-primary);
}

.empty-docs {
  text-align: center;
  padding: 40px;
  color: #999;
}

.documents-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.doc-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px;
  background: var(--bg-secondary);
  border-radius: 12px;
}

.doc-info {
  display: flex;
  align-items: center;
  gap: 12px;
  flex: 1;
}

.doc-icon {
  width: 32px;
  height: 32px;
  color: var(--accent-color);
  flex-shrink: 0;
}

.doc-details {
  flex: 1;
}

.doc-name {
  font-weight: 500;
  color: var(--text-primary);
  margin-bottom: 4px;
}

.doc-meta {
  display: flex;
  gap: 12px;
  font-size: 12px;
  color: var(--text-tertiary);
}

.status-completed {
  color: #4caf50;
  font-weight: 500;
}

.status-processing {
  color: #ff9800;
  font-weight: 500;
}

.status-failed {
  color: #f44336;
  font-weight: 500;
}

.delete-btn-small {
  padding: 6px 12px;
  background: none;
  border: 1px solid #ddd;
  border-radius: 6px;
  color: #666;
  font-size: 13px;
  cursor: pointer;
  transition: all 0.2s;
}

.delete-btn-small:hover {
  border-color: #f44336;
  color: #f44336;
  background: #fff5f5;
}

.delete-btn-small svg {
  width: 16px;
  height: 16px;
}

.doc-actions {
  display: flex;
  gap: 8px;
}

.download-btn-small {
  padding: 6px 12px;
  background: none;
  border: 1px solid #ddd;
  border-radius: 6px;
  color: #666;
  font-size: 13px;
  cursor: pointer;
  transition: all 0.2s;
}

.download-btn-small:hover {
  border-color: #4caf50;
  color: #4caf50;
  background: #f0fff0;
}

.download-btn-small svg {
  width: 16px;
  height: 16px;
}

/* 加载状态 */
.loading-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 80px 20px;
}

.loading-docs {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  padding: 40px;
  color: var(--text-tertiary);
}

.spinner {
  width: 40px;
  height: 40px;
  border: 3px solid var(--border-color);
  border-top: 3px solid var(--accent-color);
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

.spinner-small {
  width: 16px;
  height: 16px;
  border: 2px solid var(--border-color);
  border-top: 2px solid var(--accent-color);
  border-radius: 50%;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

/* 标签页 */
.tabs {
  display: flex;
  gap: 8px;
  margin-bottom: 24px;
  border-bottom: 2px solid var(--border-color);
}

.tab {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 20px;
  background: none;
  border: none;
  border-bottom: 2px solid transparent;
  color: var(--text-secondary);
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.3s;
  margin-bottom: -2px;
}

.tab svg {
  width: 18px;
  height: 18px;
}

.tab:hover {
  color: var(--accent-color);
}

.tab.active {
  color: var(--accent-color);
  border-bottom-color: var(--accent-color);
}

.tab-content {
  animation: fadeIn 0.3s;
}

@keyframes fadeIn {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}

/* 上传部分优化 */
.upload-section {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 24px;
}

.upload-hint {
  font-size: 13px;
  color: var(--text-tertiary);
}

.upload-btn.uploading {
  opacity: 0.7;
  cursor: not-allowed;
}

/* 文档部分优化 */
.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.refresh-btn {
  background: none;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  padding: 6px;
  cursor: pointer;
  color: var(--text-secondary);
  transition: all 0.2s;
}

.refresh-btn:hover {
  border-color: var(--accent-color);
  color: var(--accent-color);
  background: var(--accent-bg);
}

.refresh-btn svg {
  width: 18px;
  height: 18px;
  display: block;
}

.empty-icon-svg {
  width: 64px;
  height: 64px;
  color: var(--border-color);
  margin-bottom: 16px;
}

.status-badge {
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 11px;
  font-weight: 600;
}

.status-badge.status-completed {
  background: #e8f5e9;
  color: #4caf50;
}

.status-badge.status-processing {
  background: #fff3e0;
  color: #ff9800;
}

.status-badge.status-failed {
  background: #ffebee;
  color: #f44336;
}

.status-badge.status-pending {
  background: #f5f5f5;
  color: #999;
}

/* 模态框优化 */
.modal-header .kb-desc {
  margin: 8px 0 0 0;
  font-size: 14px;
}

/* 使用案例部分 */
.examples-content {
  padding: 24px 0;
}

.examples-header {
  margin-bottom: 32px;
}

.examples-header h3 {
  font-size: 20px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 8px 0;
}

.examples-header p {
  font-size: 14px;
  color: var(--text-secondary);
  margin: 0;
}

.examples-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(400px, 1fr));
  gap: 24px;
}

.example-card {
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-radius: 16px;
  padding: 24px;
  display: flex;
  gap: 20px;
  transition: all 0.2s;
}

.example-card:hover {
  border-color: var(--accent-color);
  box-shadow: 0 4px 12px var(--focus-ring);
}

.example-icon {
  width: 56px;
  height: 56px;
  border-radius: 14px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.example-icon svg {
  width: 28px;
  height: 28px;
}

.example-content {
  flex: 1;
  min-width: 0;
}

.example-name {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 8px 0;
}

.example-description {
  font-size: 13px;
  color: var(--text-secondary);
  margin: 0 0 16px 0;
  line-height: 1.6;
}

.example-prompt {
  background: var(--bg-primary);
  border: 1px solid var(--border-color);
  border-radius: 10px;
  overflow: hidden;
}

.prompt-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 10px 14px;
  border-bottom: 1px solid var(--border-color);
  background: var(--bg-secondary);
}

.prompt-label {
  font-size: 12px;
  font-weight: 600;
  color: var(--text-tertiary);
}

.copy-btn {
  width: 28px;
  height: 28px;
  border: none;
  background: transparent;
  border-radius: 6px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--text-secondary);
  transition: all 0.2s;
}

.copy-btn:hover {
  background: var(--hover-bg);
  color: var(--accent-color);
}

.copy-btn svg {
  width: 14px;
  height: 14px;
}

.prompt-text {
  margin: 0;
  padding: 14px;
  font-size: 13px;
  font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
  line-height: 1.7;
  color: var(--text-primary);
  white-space: pre-wrap;
  word-break: break-word;
  max-height: 200px;
  overflow-y: auto;
  background: var(--bg-primary);
}
</style>
