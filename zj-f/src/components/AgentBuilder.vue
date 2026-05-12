<template>
  <div class="agent-builder-container">
    <!-- 页面头部 -->
    <header class="builder-header">
      <div class="header-left">
        <button class="back-btn" @click="handleBack">
          <svg viewBox="0 0 24 24" fill="none">
            <path d="M15 19l-7-7 7-7" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
          </svg>
          <span>{{ t('agentBuilder.back') }}</span>
        </button>
        <div>
          <h1 class="page-title">{{ isEdit ? t('agentBuilder.editAgent') : t('agentBuilder.createAgent') }}</h1>
          <p class="page-description">{{ t('agentBuilder.description') }}</p>
        </div>
      </div>
      <div class="header-actions">
        <button class="btn-secondary" @click="handlePreview">
          <svg viewBox="0 0 24 24" fill="none">
            <path d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" stroke="currentColor" stroke-width="2"/>
            <path d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" stroke="currentColor" stroke-width="2"/>
          </svg>
          <span>{{ t('agentBuilder.preview') }}</span>
        </button>
        <button class="btn-primary" @click="handleSave" :disabled="!isFormValid">
          <svg viewBox="0 0 24 24" fill="none">
            <path d="M5 13l4 4L19 7" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
          </svg>
          <span>{{ isEdit ? t('agentBuilder.save') : t('agentBuilder.create') }}</span>
        </button>
      </div>
    </header>

    <!-- 主内容区 -->
    <div class="builder-content">
      <!-- 左侧表单 -->
      <div class="form-section">
        <!-- 基本信息 -->
        <section class="form-group">
          <h2 class="section-title">{{ t('agentBuilder.basicInfo') }}</h2>

          <div class="form-field">
            <label class="field-label">{{ t('agentBuilder.name') }} *</label>
            <input
              v-model="form.name"
              type="text"
              class="field-input"
              :placeholder="t('agentBuilder.namePlaceholder')"
              maxlength="50"
            />
            <div class="field-hint">{{ form.name.length }}/50</div>
          </div>

          <div class="form-field">
            <label class="field-label">{{ t('agentBuilder.description') }}</label>
            <textarea
              v-model="form.description"
              class="field-textarea"
              :placeholder="t('agentBuilder.descriptionPlaceholder')"
              rows="3"
              maxlength="200"
            />
            <div class="field-hint">{{ form.description.length }}/200</div>
          </div>

          <div class="form-field">
            <label class="field-label">{{ t('agentBuilder.type') }} *</label>
            <div class="type-selector">
              <button
                v-for="type in agentTypes"
                :key="type.value"
                class="type-option"
                :class="{ selected: form.type === type.value }"
                @click="form.type = type.value"
              >
                <div class="type-icon" :style="{ background: type.gradient }">
                  <span v-html="type.icon"></span>
                </div>
                <div class="type-info">
                  <div class="type-name">{{ type.label }}</div>
                  <div class="type-desc">{{ type.description }}</div>
                </div>
              </button>
            </div>
          </div>

          <div class="form-field">
            <label class="field-label">{{ t('agentBuilder.avatar') }}</label>
            <div class="avatar-selector">
              <div
                v-for="avatar in avatarOptions"
                :key="avatar"
                class="avatar-option"
                :class="{ selected: form.avatar === avatar }"
                :style="{ background: avatar }"
                @click="form.avatar = avatar"
              >
                <svg v-if="form.avatar === avatar" viewBox="0 0 24 24" fill="none">
                  <path d="M5 13l4 4L19 7" stroke="white" stroke-width="2" stroke-linecap="round"/>
                </svg>
              </div>
            </div>
          </div>
        </section>

        <!-- 提示词配置 -->
        <section class="form-group">
          <h2 class="section-title">{{ t('agentBuilder.promptConfig') }}</h2>

          <div class="form-field">
            <label class="field-label">{{ t('agentBuilder.systemPrompt') }} *</label>
            <textarea
              v-model="form.systemPrompt"
              class="field-textarea code-editor"
              :placeholder="t('agentBuilder.systemPromptPlaceholder')"
              rows="10"
            />
            <div class="field-hint">
              {{ t('agentBuilder.promptHint') }}
              <a href="#" @click.prevent>{{ t('agentBuilder.viewGuide') }}</a>
            </div>
          </div>

          <div class="form-field">
            <label class="field-label">{{ t('agentBuilder.welcomeMessage') }}</label>
            <input
              v-model="form.welcomeMessage"
              type="text"
              class="field-input"
              :placeholder="t('agentBuilder.welcomeMessagePlaceholder')"
            />
          </div>
        </section>

        <!-- 知识库配置 -->
        <section class="form-group">
          <h2 class="section-title">{{ t('agentBuilder.knowledgeBase') }}</h2>

          <div class="form-field">
            <label class="field-label">{{ t('agentBuilder.selectKnowledge') }}</label>
            <div class="knowledge-selector">
              <div
                v-for="kb in knowledgeBases"
                :key="kb.id"
                class="knowledge-option"
                :class="{ selected: form.knowledgeBaseIds.includes(kb.id) }"
                @click="toggleKnowledgeBase(kb.id)"
              >
                <svg v-if="form.knowledgeBaseIds.includes(kb.id)" viewBox="0 0 24 24" fill="none">
                  <path d="M5 13l4 4L19 7" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                </svg>
                <svg v-else viewBox="0 0 24 24" fill="none">
                  <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2"/>
                </svg>
                <div>
                  <div class="kb-name">{{ kb.name }}</div>
                  <div class="kb-docs">{{ kb.document_count || 0 }} {{ t('agentBuilder.documents') }}</div>
                </div>
              </div>
            </div>
          </div>
        </section>

        <!-- 模型配置 -->
        <section class="form-group">
          <h2 class="section-title">{{ t('agentBuilder.modelConfig') }}</h2>

          <div class="form-field">
            <label class="field-label">{{ t('agentBuilder.selectModel') }} *</label>
            <select v-model="form.modelId" class="field-select">
              <option value="">{{ t('agentBuilder.selectModelPlaceholder') }}</option>
              <option v-for="model in availableModels" :key="model.id" :value="model.id">
                {{ model.name }}
              </option>
            </select>
          </div>

          <div class="form-row">
            <div class="form-field">
              <label class="field-label">{{ t('agentBuilder.temperature') }}</label>
              <div class="range-slider">
                <input
                  v-model.number="form.temperature"
                  type="range"
                  min="0"
                  max="100"
                  class="slider"
                />
                <span class="slider-value">{{ form.temperature / 100 }}</span>
              </div>
            </div>

            <div class="form-field">
              <label class="field-label">{{ t('agentBuilder.maxTokens') }}</label>
              <input
                v-model.number="form.maxTokens"
                type="number"
                class="field-input"
                min="1"
                max="128000"
                step="1000"
              />
            </div>
          </div>
        </section>
      </div>

      <!-- 右侧预览 -->
      <div class="preview-section">
        <div class="preview-card">
          <div class="preview-header">
            <div class="agent-avatar-preview" :style="{ background: form.avatar }">
              <span v-html="getAgentTypeIcon(form.type)"></span>
            </div>
            <div class="agent-info">
              <h3 class="agent-name-preview">{{ form.name || t('agentBuilder.untitled') }}</h3>
              <p class="agent-desc-preview">{{ form.description || t('agentBuilder.noDescription') }}</p>
            </div>
          </div>
          <div class="preview-body">
            <div class="preview-message">
              {{ form.welcomeMessage || t('agentBuilder.defaultWelcome') }}
            </div>
          </div>
        </div>

        <div class="preview-tips">
          <h4>{{ t('agentBuilder.tips') }}</h4>
          <ul>
            <li>{{ t('agentBuilder.tip1') }}</li>
            <li>{{ t('agentBuilder.tip2') }}</li>
            <li>{{ t('agentBuilder.tip3') }}</li>
          </ul>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useLanguage } from '../composables/useLanguage'
import router from '../router'
import { iconPaths } from '../composables/useIcons'
import { getKnowledgeBases, getUserAvailableModels, getAgent, createAgent, updateAgent } from '../api/index.js'

const { t } = useLanguage()

// 是否是编辑模式
const isEdit = ref(false)
const editAgentId = ref(null)
const loading = ref(false)
const saving = ref(false)

// 表单数据
const form = ref({
  name: '',
  description: '',
  type: 'custom',
  avatar: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
  systemPrompt: '',
  welcomeMessage: '',
  knowledgeBaseIds: [],
  temperature: 70,
  maxTokens: 4000
})

// 智能体类型选项
const agentTypes = [
  {
    value: 'meeting_assistant',
    label: '会议助手',
    description: '用于会议记录整理和总结',
    icon: iconPaths.agent.paths[0],
    gradient: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)'
  },
  {
    value: 'document_summarizer',
    label: '文档助手',
    description: '用于文档摘要和内容提取',
    icon: iconPaths.agent.paths[0],
    gradient: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)'
  },
  {
    value: 'qa_assistant',
    label: '问答助手',
    description: '基于知识库回答问题',
    icon: iconPaths.agent.paths[0],
    gradient: 'linear-gradient(135deg, #43e97b 0%, #38f9d7 100%)'
  },
  {
    value: 'data_extractor',
    label: '数据抽取',
    description: '从文本中提取结构化数据',
    icon: iconPaths.agent.paths[0],
    gradient: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)'
  },
  {
    value: 'custom',
    label: '自定义',
    description: '完全自定义您的智能体',
    icon: iconPaths.agent.paths[0],
    gradient: 'linear-gradient(135deg, #fa709a 0%, #fee140 100%)'
  }
]

// 头像选项
const avatarOptions = [
  'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
  'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
  'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)',
  'linear-gradient(135deg, #43e97b 0%, #38f9d7 100%)',
  'linear-gradient(135deg, #fa709a 0%, #fee140 100%)',
  'linear-gradient(135deg, #30cfd0 0%, #330867 100%)',
  'linear-gradient(135deg, #a8edea 0%, #fed6e3 100%)',
  'linear-gradient(135deg, #ff9a9e 0%, #fecfef 100%)',
  'linear-gradient(135deg, #ffecd2 0%, #fcb69f 100%)',
  'linear-gradient(135deg, #ff6e7f 0%, #bfe9ff 100%)'
]

// 知识库列表
const knowledgeBases = ref([])

// 可用模型列表
const availableModels = ref([])

// 表单验证
const isFormValid = computed(() => {
  return form.value.name.trim() && form.value.systemPrompt.trim()
})

// 获取智能体类型图标
const getAgentTypeIcon = (type) => {
  const typeConfig = agentTypes.find(t => t.value === type)
  return `<svg viewBox="0 0 24 24" fill="none"><path d="${typeConfig?.icon || ''}" stroke="white" stroke-width="2" stroke-linecap="round"/></svg>`
}

// 切换知识库选择
const toggleKnowledgeBase = (id) => {
  const index = form.value.knowledgeBaseIds.indexOf(id)
  if (index > -1) {
    form.value.knowledgeBaseIds.splice(index, 1)
  } else {
    form.value.knowledgeBaseIds.push(id)
  }
}

// 返回
const handleBack = () => {
  router.back()
}

// 预览
const handlePreview = () => {
  // TODO: 打开预览对话框
  console.log('预览智能体')
}

// 加载知识库列表
const loadKnowledgeBases = async () => {
  try {
    const response = await getKnowledgeBases()
    const list = Array.isArray(response) ? response : (response.results || [])
    knowledgeBases.value = list.map(kb => ({
      id: kb.id,
      name: kb.name,
      document_count: kb.document_count || 0
    }))
  } catch (e) {
    console.warn('加载知识库列表失败:', e)
    knowledgeBases.value = []
  }
}

// 加载可用模型
const loadAvailableModels = async () => {
  try {
    const response = await getUserAvailableModels()
    const list = Array.isArray(response) ? response : (response.results || [])
    availableModels.value = list.map(model => ({
      id: model.id,
      name: model.name
    }))
  } catch (e) {
    console.warn('加载模型列表失败:', e)
    availableModels.value = []
  }
}

// 加载智能体数据（编辑模式）
const loadAgentData = async (agentId) => {
  loading.value = true
  try {
    const response = await getAgent(agentId)
    form.value = {
      name: response.name || '',
      description: response.description || '',
      type: response.type || 'custom',
      avatar: response.avatar || avatarOptions[0],
      systemPrompt: response.system_prompt || '',
      welcomeMessage: response.welcome_message || '',
      knowledgeBaseIds: response.knowledge_base_ids || [],
      temperature: response.temperature ? response.temperature * 100 : 70,
      maxTokens: response.max_tokens || 4000
    }
  } catch (e) {
    console.error('加载智能体数据失败:', e)
    alert('加载智能体数据失败: ' + (e.response?.data?.error || e.message))
  } finally {
    loading.value = false
  }
}

// 保存
const handleSave = async () => {
  if (!isFormValid.value) return

  saving.value = true
  try {
    const agentData = {
      name: form.value.name.trim(),
      description: form.value.description.trim(),
      type: form.value.type,
      avatar: form.value.avatar,
      system_prompt: form.value.systemPrompt.trim(),
      welcome_message: form.value.welcomeMessage.trim(),
      knowledge_base_ids: form.value.knowledgeBaseIds,
      temperature: form.value.temperature / 100,
      max_tokens: form.value.maxTokens,
      is_active: true
    }

    if (isEdit.value) {
      await updateAgent(editAgentId.value, agentData)
    } else {
      await createAgent(agentData)
    }

    router.navigate('workbench')
  } catch (e) {
    console.error('保存失败:', e)
    alert('保存失败: ' + (e.response?.data?.error || e.message))
  } finally {
    saving.value = false
  }
}

// 初始化
onMounted(async () => {
  // 并行加载数据
  await Promise.all([
    loadKnowledgeBases(),
    loadAvailableModels()
  ])

  // 检查是否是编辑模式
  if (router.params.agentId) {
    isEdit.value = true
    editAgentId.value = router.params.agentId
    await loadAgentData(router.params.agentId)
  }
})
</script>

<style scoped>
.agent-builder-container {
  height: 100%;
  display: flex;
  flex-direction: column;
  background: var(--bg-secondary);
}

.builder-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  padding: 20px 24px;
  background: var(--bg-primary);
  border-bottom: 1px solid var(--border-color);
}

.header-left {
  display: flex;
  gap: 16px;
  align-items: flex-start;
}

.back-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  background: transparent;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  color: var(--text-secondary);
  cursor: pointer;
  transition: all 0.2s;
}

.back-btn:hover {
  background: var(--hover-bg);
  color: var(--text-primary);
}

.back-btn svg {
  width: 18px;
  height: 18px;
}

.page-title {
  font-size: 20px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 4px 0;
}

.page-description {
  font-size: 14px;
  color: var(--text-secondary);
  margin: 0;
}

.header-actions {
  display: flex;
  gap: 12px;
}

.btn-secondary, .btn-primary {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 16px;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-secondary {
  background: transparent;
  border: 1px solid var(--border-color);
  color: var(--text-primary);
}

.btn-secondary:hover {
  background: var(--hover-bg);
}

.btn-primary {
  background: var(--accent-color);
  border: none;
  color: white;
}

.btn-primary:hover:not(:disabled) {
  opacity: 0.9;
}

.btn-primary:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.btn-secondary svg, .btn-primary svg {
  width: 16px;
  height: 16px;
}

.builder-content {
  flex: 1;
  display: grid;
  grid-template-columns: 1fr 380px;
  gap: 24px;
  padding: 24px;
  overflow: hidden;
}

.form-section {
  overflow-y: auto;
  padding-right: 16px;
}

.form-group {
  background: var(--bg-primary);
  border-radius: 12px;
  padding: 24px;
  margin-bottom: 20px;
}

.section-title {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 20px 0;
}

.form-field {
  margin-bottom: 20px;
}

.form-field:last-child {
  margin-bottom: 0;
}

.field-label {
  display: block;
  font-size: 14px;
  font-weight: 500;
  color: var(--text-primary);
  margin-bottom: 8px;
}

.field-input, .field-select, .field-textarea {
  width: 100%;
  padding: 10px 14px;
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-radius: 8px;
  font-size: 14px;
  color: var(--text-primary);
  transition: all 0.2s;
}

.field-input:focus, .field-select:focus, .field-textarea:focus {
  outline: none;
  border-color: var(--accent-color);
}

.field-textarea {
  resize: vertical;
  min-height: 80px;
}

.code-editor {
  font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
  font-size: 13px;
  line-height: 1.6;
}

.field-hint {
  font-size: 12px;
  color: var(--text-tertiary);
  margin-top: 6px;
}

.field-hint a {
  color: var(--accent-color);
  text-decoration: none;
}

.field-hint a:hover {
  text-decoration: underline;
}

/* 类型选择器 */
.type-selector {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 12px;
}

.type-option {
  display: flex;
  gap: 12px;
  padding: 12px;
  background: var(--bg-secondary);
  border: 2px solid var(--border-color);
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.2s;
}

.type-option:hover {
  border-color: var(--accent-color);
}

.type-option.selected {
  border-color: var(--accent-color);
  background: var(--accent-bg);
}

.type-icon {
  width: 40px;
  height: 40px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.type-icon svg {
  width: 20px;
  height: 20px;
}

.type-info {
  flex: 1;
  min-width: 0;
}

.type-name {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 2px;
}

.type-desc {
  font-size: 12px;
  color: var(--text-secondary);
}

/* 头像选择器 */
.avatar-selector {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 12px;
}

.avatar-option {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  border: 3px solid transparent;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
}

.avatar-option:hover {
  transform: scale(1.1);
}

.avatar-option.selected {
  border-color: var(--accent-color);
}

.avatar-option svg {
  width: 20px;
  height: 20px;
}

/* 知识库选择器 */
.knowledge-selector {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.knowledge-option {
  display: flex;
  gap: 12px;
  padding: 12px;
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
}

.knowledge-option:hover {
  border-color: var(--accent-color);
}

.knowledge-option.selected {
  border-color: var(--accent-color);
  background: var(--accent-bg);
}

.knowledge-option svg {
  width: 20px;
  height: 20px;
  flex-shrink: 0;
  color: var(--text-secondary);
}

.knowledge-option.selected svg {
  color: var(--accent-color);
}

.kb-name {
  font-size: 14px;
  font-weight: 500;
  color: var(--text-primary);
}

.kb-docs {
  font-size: 12px;
  color: var(--text-tertiary);
}

/* 表单行 */
.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}

/* 滑块 */
.range-slider {
  display: flex;
  align-items: center;
  gap: 12px;
}

.slider {
  flex: 1;
  -webkit-appearance: none;
  height: 4px;
  background: var(--border-color);
  border-radius: 2px;
  outline: none;
}

.slider::-webkit-slider-thumb {
  -webkit-appearance: none;
  width: 16px;
  height: 16px;
  background: var(--accent-color);
  border-radius: 50%;
  cursor: pointer;
}

.slider-value {
  font-size: 14px;
  color: var(--text-primary);
  min-width: 40px;
  text-align: right;
}

/* 预览区域 */
.preview-section {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.preview-card {
  background: var(--bg-primary);
  border-radius: 12px;
  padding: 20px;
  border: 1px solid var(--border-color);
}

.preview-header {
  display: flex;
  gap: 16px;
  margin-bottom: 20px;
  padding-bottom: 20px;
  border-bottom: 1px solid var(--border-color);
}

.agent-avatar-preview {
  width: 64px;
  height: 64px;
  border-radius: 16px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.agent-avatar-preview svg {
  width: 32px;
  height: 32px;
}

.agent-info {
  flex: 1;
}

.agent-name-preview {
  font-size: 18px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 8px 0;
}

.agent-desc-preview {
  font-size: 14px;
  color: var(--text-secondary);
  margin: 0;
}

.preview-body {
  padding: 16px;
  background: var(--bg-secondary);
  border-radius: 8px;
}

.preview-message {
  font-size: 14px;
  color: var(--text-primary);
  line-height: 1.6;
}

.preview-tips {
  background: var(--bg-primary);
  border-radius: 12px;
  padding: 20px;
  border: 1px solid var(--border-color);
}

.preview-tips h4 {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 12px 0;
}

.preview-tips ul {
  list-style: none;
  padding: 0;
  margin: 0;
}

.preview-tips li {
  font-size: 13px;
  color: var(--text-secondary);
  padding-left: 20px;
  margin-bottom: 8px;
  position: relative;
}

.preview-tips li::before {
  content: '•';
  position: absolute;
  left: 6px;
  color: var(--accent-color);
}

/* 滚动条样式 */
::-webkit-scrollbar {
  width: 6px;
}

::-webkit-scrollbar-track {
  background: transparent;
}

::-webkit-scrollbar-thumb {
  background: var(--scrollbar-thumb);
  border-radius: 3px;
}

::-webkit-scrollbar-thumb:hover {
  background: var(--scrollbar-thumb-hover);
}
</style>
