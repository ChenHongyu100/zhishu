<template>
  <div class="kbtool">
    <Toast :message="toastMessage" :type="toastType" :show="toastVisible" @close="toastVisible = false" />

    <header class="kbtool-header">
      <div class="kbtool-header-left">
        <h1 class="kbtool-title">知识库链接工具</h1>
        <p class="kbtool-subtitle">创建、管理和使用您的知识库</p>
      </div>
      <button v-if="showClose" class="icon-btn" type="button" title="关闭" @click="$emit('close')">
        <svg viewBox="0 0 24 24" fill="none">
          <path d="M6 18L18 6M6 6l12 12" stroke="currentColor" stroke-width="2" stroke-linecap="round" />
        </svg>
      </button>
    </header>

    <div v-if="knowledgeBases.length > 0" class="card">
      <h2 class="section-title">选择已有知识库</h2>
      <div class="row">
        <div class="form-group">
          <label for="kb-select">知识库</label>
          <select id="kb-select" v-model="selectedExistingId">
            <option value="">请选择</option>
            <option v-for="kb in knowledgeBases" :key="kb.id" :value="String(kb.id)">
              {{ kb.name }}
            </option>
          </select>
        </div>
        <button type="button" class="btn" :disabled="!selectedExistingId" @click="useExistingKB">
          使用
        </button>
      </div>
    </div>

    <div v-if="currentKB" class="kb-info">
      <h3 class="kb-info-title">当前知识库</h3>
      <div class="kb-info-grid">
        <div><strong>名称:</strong> {{ currentKB.name }}</div>
        <div><strong>ID:</strong> {{ currentKB.id }}</div>
        <div class="kb-info-desc"><strong>描述:</strong> {{ currentKB.description || '暂无描述' }}</div>
      </div>
    </div>

    <div class="tab-container">
      <button class="tab" :class="{ active: activeTab === 'create' }" type="button" @click="activeTab = 'create'">
        创建知识库
      </button>
      <button
        class="tab"
        :class="{ active: activeTab === 'upload' }"
        type="button"
        :disabled="!currentKB"
        @click="activeTab = 'upload'"
      >
        上传文档
      </button>
      <button
        class="tab"
        :class="{ active: activeTab === 'search' }"
        type="button"
        :disabled="!currentKB"
        @click="activeTab = 'search'"
      >
        搜索
      </button>
      <button
        class="tab"
        :class="{ active: activeTab === 'rag' }"
        type="button"
        :disabled="!currentKB"
        @click="activeTab = 'rag'"
      >
        RAG查询
      </button>
    </div>

    <section v-show="activeTab === 'create'" class="card">
      <h2 class="section-title">创建新知识库</h2>
      <div class="form-group">
        <label for="kb-name-input">知识库名称</label>
        <input id="kb-name-input" v-model.trim="createForm.name" type="text" placeholder="输入知识库名称" />
      </div>
      <div class="form-group">
        <label for="kb-description-input">知识库描述</label>
        <textarea
          id="kb-description-input"
          v-model.trim="createForm.description"
          placeholder="输入知识库描述（可选）"
        />
      </div>
      <button class="btn" type="button" :disabled="creating" @click="handleCreateKB">
        {{ creating ? '创建中...' : '创建知识库' }}
      </button>

      <div v-if="createResult" class="result">
        <h3>创建成功</h3>
        <div><strong>知识库ID:</strong> {{ createResult.id }}</div>
        <div><strong>名称:</strong> {{ createResult.name }}</div>
        <div><strong>描述:</strong> {{ createResult.description || '暂无描述' }}</div>
      </div>
    </section>

    <section v-show="activeTab === 'upload'" class="card">
      <h2 class="section-title">上传文档到知识库</h2>
      <div class="form-group">
        <label for="doc-file">选择文档 (.docx)</label>
        <input id="doc-file" ref="fileInputRef" type="file" accept=".docx" @change="handleFileChange" />
      </div>
      <button class="btn" type="button" :disabled="!currentKB || !selectedFile || uploading" @click="handleUpload">
        {{ uploading ? '上传中...' : '上传文档' }}
      </button>

      <div v-if="uploadResult" class="result">
        <h3>上传成功</h3>
        <div><strong>文档ID:</strong> {{ uploadResult.id }}</div>
        <div><strong>文件名:</strong> {{ uploadResult.name }}</div>
        <div><strong>状态:</strong> {{ uploadResult.status }}</div>
      </div>
    </section>

    <section v-show="activeTab === 'search'" class="card">
      <h2 class="section-title">搜索知识库</h2>
      <div class="form-group">
        <label for="search-query">搜索关键词</label>
        <input id="search-query" v-model.trim="searchQuery" type="text" placeholder="输入搜索关键词" />
      </div>
      <label class="checkbox">
        <input v-model="useVector" type="checkbox" />
        使用向量搜索
      </label>
      <button class="btn" type="button" :disabled="!currentKB || !searchQuery || searching" @click="handleSearch">
        {{ searching ? '搜索中...' : '搜索' }}
      </button>

      <div v-if="searchResult" class="result">
        <h3>搜索结果</h3>
        <div><strong>搜索方式:</strong> {{ searchResult.method }}</div>
        <div><strong>结果数量:</strong> {{ searchResult.total }}</div>
        <ul v-if="Array.isArray(searchResult.results) && searchResult.results.length > 0" class="result-list">
          <li v-for="(item, idx) in searchResult.results" :key="idx" class="result-item">
            <h4 class="result-item-title">结果 {{ idx + 1 }}</h4>
            <div><strong>文档ID:</strong> {{ item.document_id ?? item.id }}</div>
            <div><strong>文档名:</strong> {{ item.filename ?? item.name }}</div>
            <div class="snippet"><strong>内容片段:</strong> {{ getSnippet(item.content) }}</div>
          </li>
        </ul>
        <div v-else class="muted">没有找到匹配的结果</div>
      </div>
    </section>

    <section v-show="activeTab === 'rag'" class="card">
      <h2 class="section-title">RAG查询</h2>
      <div class="form-group">
        <label for="rag-query">查询内容</label>
        <textarea id="rag-query" v-model.trim="ragQuery" placeholder="输入您的问题" />
      </div>
      <button class="btn" type="button" :disabled="!currentKB || !ragQuery || ragging" @click="handleRag">
        {{ ragging ? '查询中...' : '查询' }}
      </button>

      <div v-if="ragResult" class="result">
        <h3>RAG查询结果</h3>
        <div class="answer"><strong>回答:</strong> {{ ragResult.answer || '无回答' }}</div>
        <div v-if="Array.isArray(ragResult.context) && ragResult.context.length > 0">
          <h4 class="context-title">上下文</h4>
          <ul class="result-list">
            <li v-for="(ctx, idx) in ragResult.context" :key="idx" class="result-item">
              <strong>上下文 {{ idx + 1 }}:</strong> {{ getSnippet(ctx, 150) }}
            </li>
          </ul>
        </div>
      </div>
    </section>
  </div>
</template>

<script setup>
import { computed, ref, watch } from 'vue'
import Toast from './Toast.vue'
import { createKnowledgeBase, ragQueryKB, searchInKB, uploadDocumentToKB } from '../api/index.js'

const props = defineProps({
  knowledgeBases: {
    type: Array,
    default: () => []
  },
  initialKB: {
    type: Object,
    default: null
  },
  showClose: {
    type: Boolean,
    default: true
  }
})

const emit = defineEmits(['close', 'created', 'selected'])

const activeTab = ref('create')

const currentKB = ref(props.initialKB)
watch(
  () => props.initialKB,
  (kb) => {
    if (kb) currentKB.value = kb
  }
)

const selectedExistingId = ref('')
const existingKBMap = computed(() => {
  const map = new Map()
  for (const kb of props.knowledgeBases) map.set(String(kb?.id), kb)
  return map
})

const createForm = ref({ name: '', description: '' })
const createResult = ref(null)
const creating = ref(false)

const selectedFile = ref(null)
const fileInputRef = ref(null)
const uploadResult = ref(null)
const uploading = ref(false)

const searchQuery = ref('')
const useVector = ref(true)
const searchResult = ref(null)
const searching = ref(false)

const ragQuery = ref('')
const ragResult = ref(null)
const ragging = ref(false)

const toastVisible = ref(false)
const toastMessage = ref('')
const toastType = ref('success')
const showToast = (message, type = 'success') => {
  toastMessage.value = message
  toastType.value = type
  toastVisible.value = true
}

const useExistingKB = () => {
  const kb = existingKBMap.value.get(selectedExistingId.value)
  if (!kb) return
  currentKB.value = kb
  activeTab.value = 'upload'
  showToast(`已选择知识库「${kb.name}」`, 'success')
  emit('selected', kb)
}

const handleCreateKB = async () => {
  if (creating.value) return

  const name = createForm.value.name?.trim()
  const description = createForm.value.description?.trim()
  if (!name) return showToast('请输入知识库名称', 'warning')

  creating.value = true
  createResult.value = null
  try {
    const kb = await createKnowledgeBase({ name, description })
    currentKB.value = kb
    createResult.value = kb
    selectedExistingId.value = String(kb?.id ?? '')
    showToast('知识库创建成功', 'success')
    activeTab.value = 'upload'
    createForm.value = { name: '', description: '' }
    emit('created', kb)
    emit('selected', kb)
  } catch (error) {
    const msg = error?.response?.data?.error || error?.response?.data?.detail || error?.message || '创建失败'
    showToast(`创建失败: ${msg}`, 'error')
  } finally {
    creating.value = false
  }
}

const handleFileChange = (e) => {
  const file = e.target.files?.[0]
  selectedFile.value = file || null
  uploadResult.value = null
  if (file && !file.name.endsWith('.docx')) {
    showToast('仅支持 .docx 格式的文档', 'error')
    selectedFile.value = null
    if (fileInputRef.value) fileInputRef.value.value = ''
  }
}

const handleUpload = async () => {
  if (!currentKB.value) return
  if (!selectedFile.value) return showToast('请选择一个文档', 'warning')
  if (uploading.value) return

  uploading.value = true
  uploadResult.value = null
  try {
    const doc = await uploadDocumentToKB(currentKB.value.id, selectedFile.value)
    uploadResult.value = doc
    showToast('文档上传成功', 'success')
    selectedFile.value = null
    if (fileInputRef.value) fileInputRef.value.value = ''
  } catch (error) {
    const msg = error?.response?.data?.error || error?.response?.data?.detail || error?.message || '上传失败'
    showToast(`上传失败: ${msg}`, 'error')
  } finally {
    uploading.value = false
  }
}

const handleSearch = async () => {
  if (!currentKB.value) return
  const query = searchQuery.value.trim()
  if (!query) return showToast('请输入搜索关键词', 'warning')
  if (searching.value) return

  searching.value = true
  searchResult.value = null
  try {
    const result = await searchInKB(currentKB.value.id, query, useVector.value)
    searchResult.value = result
  } catch (error) {
    const msg = error?.response?.data?.error || error?.response?.data?.detail || error?.message || '搜索失败'
    showToast(`搜索失败: ${msg}`, 'error')
  } finally {
    searching.value = false
  }
}

const handleRag = async () => {
  if (!currentKB.value) return
  const query = ragQuery.value.trim()
  if (!query) return showToast('请输入查询内容', 'warning')
  if (ragging.value) return

  ragging.value = true
  ragResult.value = null
  try {
    const result = await ragQueryKB(currentKB.value.id, query)
    ragResult.value = result
  } catch (error) {
    const msg = error?.response?.data?.error || error?.response?.data?.detail || error?.message || '查询失败'
    showToast(`查询失败: ${msg}`, 'error')
  } finally {
    ragging.value = false
  }
}

const getSnippet = (value, maxLen = 150) => {
  if (!value) return '无内容'
  const str = String(value)
  return str.length > maxLen ? `${str.slice(0, maxLen)}...` : str
}
</script>

<style scoped>
.kbtool {
  width: 100%;
  max-width: 1100px;
  margin: 0 auto;
  padding: 20px;
  color: #333;
}

.kbtool-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 16px;
  background-color: #4a90e2;
  color: white;
  padding: 20px;
  border-radius: 12px;
  margin-bottom: 20px;
}

.kbtool-title {
  font-size: 24px;
  margin: 0 0 6px;
}

.kbtool-subtitle {
  margin: 0;
  opacity: 0.92;
}

.icon-btn {
  background: transparent;
  border: none;
  color: inherit;
  padding: 6px;
  border-radius: 8px;
  cursor: pointer;
}

.icon-btn svg {
  width: 22px;
  height: 22px;
}

.card {
  background-color: #fff;
  border-radius: 12px;
  padding: 22px;
  margin-bottom: 18px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.section-title {
  font-size: 18px;
  margin: 0 0 14px;
  color: #4a90e2;
}

.row {
  display: flex;
  gap: 14px;
  align-items: flex-end;
  flex-wrap: wrap;
}

.form-group {
  flex: 1;
  min-width: 220px;
  margin-bottom: 14px;
}

label {
  display: block;
  margin-bottom: 8px;
  font-weight: 600;
}

input[type='text'],
input[type='file'],
textarea,
select {
  width: 100%;
  padding: 12px;
  border: 1px solid #ddd;
  border-radius: 8px;
  font-size: 14px;
  background: #fff;
}

textarea {
  resize: vertical;
  min-height: 100px;
}

.btn {
  background-color: #4a90e2;
  color: white;
  padding: 12px 18px;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  cursor: pointer;
}

.btn:disabled {
  background-color: #c8c8c8;
  cursor: not-allowed;
}

.kb-info {
  background-color: #e3f2fd;
  padding: 16px;
  border-radius: 12px;
  margin-bottom: 18px;
}

.kb-info-title {
  margin: 0 0 10px;
  font-size: 16px;
  color: #1f4b7a;
}

.kb-info-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 8px 14px;
}

.kb-info-desc {
  grid-column: 1 / -1;
}

.tab-container {
  display: flex;
  gap: 8px;
  margin-bottom: 16px;
  border-bottom: 2px solid #eee;
}

.tab {
  padding: 12px 16px;
  background: transparent;
  border: none;
  cursor: pointer;
  font-size: 14px;
  color: #666;
  border-bottom: 3px solid transparent;
}

.tab.active {
  color: #4a90e2;
  border-bottom-color: #4a90e2;
}

.tab:disabled {
  color: #bbb;
  cursor: not-allowed;
}

.result {
  margin-top: 16px;
  padding: 14px;
  background-color: #f8f9fa;
  border-radius: 10px;
  border-left: 4px solid #4a90e2;
}

.result-list {
  list-style: none;
  padding: 0;
  margin: 12px 0 0;
}

.result-item {
  padding: 10px 0;
  border-bottom: 1px solid #eee;
}

.result-item:last-child {
  border-bottom: none;
}

.result-item-title {
  margin: 0 0 6px;
  font-size: 14px;
}

.muted {
  margin-top: 10px;
  color: #666;
}

.snippet {
  margin-top: 6px;
  color: #333;
}

.checkbox {
  display: inline-flex;
  gap: 8px;
  align-items: center;
  margin-bottom: 14px;
  font-weight: 600;
  color: #333;
}

.answer {
  margin-top: 6px;
  white-space: pre-wrap;
}

.context-title {
  margin: 12px 0 6px;
  font-size: 14px;
}
</style>
