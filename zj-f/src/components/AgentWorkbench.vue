<template>
  <div class="workbench-container">
    <!-- 页面头部 -->
    <header class="workbench-header">
      <div class="header-content">
        <h1 class="page-title">{{ t('workbench.title') }}</h1>
        <p class="page-description">{{ t('workbench.description') }}</p>
      </div>
      <button class="btn-primary" @click="handleCreateAgent">
        <svg viewBox="0 0 24 24" fill="none">
          <path d="M12 5v14m-7-7h14" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
        </svg>
        <span>{{ t('workbench.createAgent') }}</span>
      </button>
    </header>

    <!-- 统计卡片 -->
    <section class="stats-section">
      <div class="stat-card">
        <div class="stat-icon" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);">
          <svg viewBox="0 0 24 24" fill="none">
            <path d="M12 2a2 2 0 012 2c0 .74-.4 1.39-1 1.73V7h1a7 7 0 017 7h1a1 1 0 011 1v3a1 1 0 01-1 1h-1v1a2 2 0 01-2 2H5a2 2 0 01-2-2v-1H2a1 1 0 01-1-1v-3a1 1 0 011-1h1a7 7 0 017-7h1V5.73c-.6-.34-1-.99-1-1.73a2 2 0 012-2" stroke="white" stroke-width="2" stroke-linecap="round"/>
          </svg>
        </div>
        <div class="stat-content">
          <div class="stat-label">{{ t('workbench.totalAgents') }}</div>
          <div class="stat-value">{{ stats.totalAgents }}</div>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-icon" style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);">
          <svg viewBox="0 0 24 24" fill="none">
            <path d="M13 10V3L4 14h7v7l9-11h-7z" stroke="white" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </div>
        <div class="stat-content">
          <div class="stat-label">{{ t('workbench.activeAgents') }}</div>
          <div class="stat-value">{{ stats.activeAgents }}</div>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-icon" style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%);">
          <svg viewBox="0 0 24 24" fill="none">
            <path d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" stroke="white" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </div>
        <div class="stat-content">
          <div class="stat-label">{{ t('workbench.totalConversations') }}</div>
          <div class="stat-value">{{ stats.totalConversations }}</div>
        </div>
      </div>

      <div class="stat-card">
        <div class="stat-icon" style="background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);">
          <svg viewBox="0 0 24 24" fill="none">
            <path d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" stroke="white" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </div>
        <div class="stat-content">
          <div class="stat-label">{{ t('workbench.todayCalls') }}</div>
          <div class="stat-value">{{ stats.todayCalls }}</div>
        </div>
      </div>
    </section>

    <!-- 智能体列表 -->
    <section class="agents-section">
      <div class="section-header">
        <h2 class="section-title">{{ t('workbench.myAgents') }}</h2>
        <div class="filter-tabs">
          <button
            v-for="tab in filterTabs"
            :key="tab.value"
            class="filter-tab"
            :class="{ active: currentFilter === tab.value }"
            @click="currentFilter = tab.value"
          >
            {{ tab.label }}
          </button>
        </div>
      </div>

      <!-- 智能体卡片网格 -->
      <div v-if="filteredAgents.length > 0" class="agents-grid">
        <div
          v-for="agent in filteredAgents"
          :key="agent.id"
          class="agent-card"
          @click="handleViewAgent(agent)"
        >
          <div class="agent-card-header">
            <div class="agent-avatar" :style="{ background: getAgentGradient(agent.type) }"
              v-html="getAgentIcon(agent.type)">
            </div>
            <div class="agent-status" :class="{ active: agent.is_active }">
              {{ agent.is_active ? t('workbench.active') : t('workbench.inactive') }}
            </div>
          </div>
          <h3 class="agent-name">{{ agent.name }}</h3>
          <p class="agent-description">{{ agent.description || t('workbench.noDescription') }}</p>
          <div class="agent-meta">
            <span class="agent-type">{{ getAgentTypeName(agent.type) }}</span>
            <span class="agent-usage">{{ agent.usage_count || 0 }} {{ t('workbench.uses') }}</span>
          </div>
	          <div class="agent-actions">
	            <button class="action-btn" @click.stop="handleChat(agent)" :title="t('workbench.startChat')">
              <svg viewBox="0 0 24 24" fill="none">
                <path d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
              </svg>
            </button>
	            <button class="action-btn" @click.stop="handleEdit(agent)" :title="t('common.edit')">
              <svg viewBox="0 0 24 24" fill="none">
                <path d="M11 4H4a2 2 0 00-2 2v14a2 2 0 002 2h14a2 2 0 002-2v-7" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                <path d="M18.5 2.5a2.121 2.121 0 013 3L12 15l-4 1 1-4 9.5-9.5z" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
              </svg>
            </button>
	            <button class="action-btn danger" @click.stop="handleDelete(agent)" :title="t('common.delete')">
              <svg viewBox="0 0 24 24" fill="none">
                <path d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
              </svg>
            </button>
          </div>
        </div>
      </div>

      <!-- 空状态 -->
      <div v-else class="empty-state">
        <svg viewBox="0 0 24 24" fill="none">
          <path d="M12 2a2 2 0 012 2c0 .74-.4 1.39-1 1.73V7h1a7 7 0 017 7h1a1 1 0 011 1v3a1 1 0 01-1 1h-1v1a2 2 0 01-2 2H5a2 2 0 01-2-2v-1H2a1 1 0 01-1-1v-3a1 1 0 011-1h1a7 7 0 017-7h1V5.73c-.6-.34-1-.99-1-1.73a2 2 0 012-2" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
        </svg>
        <h3>{{ t('workbench.noAgents') }}</h3>
        <p>{{ t('workbench.noAgentsDesc') }}</p>
        <button class="btn-primary" @click="handleCreateAgent">
          <svg viewBox="0 0 24 24" fill="none">
            <path d="M12 5v14m-7-7h14" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
          </svg>
          <span>{{ t('workbench.createFirstAgent') }}</span>
        </button>
      </div>
    </section>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useLanguage } from '../composables/useLanguage'
import router from '../router'
import { getAgents, getAgentStatistics, deleteAgent as deleteAgentApi } from '../api/index.js'

const { t } = useLanguage()

// 统计数据
const stats = ref({
  totalAgents: 0,
  activeAgents: 0,
  totalConversations: 0,
  todayCalls: 0
})

// 智能体列表
const agents = ref([])
const loading = ref(false)
const error = ref(null)

// 过滤标签
const filterTabs = [
  { label: '全部', value: 'all' },
  { label: '活跃', value: 'active' },
  { label: '会议助手', value: 'meeting_assistant' },
  { label: '文档助手', value: 'document_summarizer' },
  { label: '问答助手', value: 'qa_assistant' },
  { label: '自定义', value: 'custom' }
]

const currentFilter = ref('all')

// 过滤后的智能体列表
const filteredAgents = computed(() => {
  if (currentFilter.value === 'all') {
    return agents.value
  }
  if (currentFilter.value === 'active') {
    return agents.value.filter(a => a.is_active)
  }
  return agents.value.filter(a => a.type === currentFilter.value)
})

// 智能体类型渐变色
const agentGradients = {
  meeting_assistant: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
  document_summarizer: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
  data_extractor: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)',
  qa_assistant: 'linear-gradient(135deg, #43e97b 0%, #38f9d7 100%)',
  custom: 'linear-gradient(135deg, #fa709a 0%, #fee140 100%)'
}

// 智能体类型图标
const agentTypeIcons = {
  meeting_assistant: '<svg viewBox="0 0 24 24" fill="none"><path d="M17 20h5v-2a3 3 0 00-5.356-1.857M17 20H7m10 0v-2c0-.656-.126-1.283-.356-1.857M7 20H2v-2a3 3 0 015.356-1.857M7 20v-2c0-.656.126-1.283.356-1.857m0 0a5.002 5.002 0 019.288 0M15 7a3 3 0 11-6 0 3 3 0 016 0zm6 3a2 2 0 11-4 0 2 2 0 014 0zM7 10a2 2 0 11-4 0 2 2 0 014 0z" stroke="white" stroke-width="2" stroke-linecap="round"/></svg>',
  document_summarizer: '<svg viewBox="0 0 24 24" fill="none"><path d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" stroke="white" stroke-width="2" stroke-linecap="round"/></svg>',
  data_extractor: '<svg viewBox="0 0 24 24" fill="none"><path d="M4 7v10c0 2.21 3.582 4 8 4s8-1.79 8-4V7M4 7c0 2.21 3.582 4 8 4s8-1.79 8-4M4 7c0-2.21 3.582-4 8-4s8 1.79 8 4" stroke="white" stroke-width="2" stroke-linecap="round"/></svg>',
  qa_assistant: '<svg viewBox="0 0 24 24" fill="none"><path d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" stroke="white" stroke-width="2" stroke-linecap="round"/></svg>',
  custom: '<svg viewBox="0 0 24 24" fill="none"><path d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z" stroke="white" stroke-width="2" stroke-linecap="round"/></svg>'
}

// 智能体类型名称
const agentTypeNames = {
  meeting_assistant: '会议助手',
  document_summarizer: '文档助手',
  data_extractor: '数据抽取',
  qa_assistant: '问答助手',
  custom: '自定义'
}

// 获取智能体渐变色
const getAgentGradient = (type) => {
  return agentGradients[type] || agentGradients.custom
}

// 获取智能体图标
const getAgentIcon = (type) => {
  return agentTypeIcons[type] || agentTypeIcons.custom
}

// 获取智能体类型名称
const getAgentTypeName = (type) => {
  return agentTypeNames[type] || t('common.custom')
}

// 加载统计数据
const loadStatistics = async () => {
  try {
    const response = await getAgentStatistics()
    stats.value = {
      totalAgents: response.totalAgents || 0,
      activeAgents: response.activeAgents || 0,
      totalConversations: response.totalConversations || 0,
      todayCalls: response.todayCalls || 0
    }
  } catch (e) {
    console.warn('加载统计数据失败:', e)
    // 使用默认值
    stats.value = {
      totalAgents: 0,
      activeAgents: 0,
      totalConversations: 0,
      todayCalls: 0
    }
  }
}

// 加载智能体列表
const loadAgents = async () => {
  loading.value = true
  error.value = null
  try {
    const response = await getAgents()
    // 处理响应数据
    const list = Array.isArray(response) ? response : (response.results || [])
    agents.value = list.map(agent => ({
      id: agent.id,
      name: agent.name,
      description: agent.description || '',
      type: agent.type,
      is_active: agent.is_active,
      usage_count: agent.usage_count || 0
    }))
  } catch (e) {
    console.error('加载智能体列表失败:', e)
    error.value = e.message || '加载失败'
    agents.value = []
  } finally {
    loading.value = false
  }
}

// 刷新所有数据
const refreshAll = async () => {
  await Promise.all([loadStatistics(), loadAgents()])
}

// 创建智能体
const handleCreateAgent = () => {
  router.navigate('agentBuilder')
}

// 查看智能体
const handleViewAgent = (agent) => {
  console.log('查看智能体:', agent)
  // TODO: 打开智能体详情对话框
}

// 开始对话
const handleChat = (agent) => {
  router.navigate('chat')
  // TODO: 传递智能体 ID 到聊天界面
  // 可以通过路由参数或全局状态管理
}

// 编辑智能体
const handleEdit = (agent) => {
  router.navigate('agentBuilder', { agentId: agent.id })
}

// 删除智能体
const handleDelete = async (agent) => {
  if (confirm(`确定要删除智能体 "${agent.name}" 吗？`)) {
    try {
      await deleteAgentApi(agent.id)
      // 重新加载列表
      await refreshAll()
    } catch (e) {
      console.error('删除智能体失败:', e)
      alert('删除失败: ' + (e.response?.data?.error || e.message))
    }
  }
}

onMounted(() => {
  refreshAll()
})
</script>

<style scoped>
.workbench-container {
  height: 100%;
  overflow-y: auto;
  padding: 24px;
}

.workbench-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 32px;
}

.header-content {
  flex: 1;
}

.page-title {
  font-size: 28px;
  font-weight: 700;
  color: var(--text-primary);
  margin: 0 0 8px 0;
}

.page-description {
  font-size: 14px;
  color: var(--text-secondary);
  margin: 0;
}

.btn-primary {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 20px;
  background: var(--accent-color);
  color: white;
  border: none;
  border-radius: 10px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-primary:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 122, 255, 0.3);
}

.btn-primary svg {
  width: 18px;
  height: 18px;
}

/* 统计卡片 */
.stats-section {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 20px;
  margin-bottom: 32px;
}

.stat-card {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 20px;
  background: var(--bg-primary);
  border-radius: 12px;
  border: 1px solid var(--border-color);
  transition: all 0.2s;
}

.stat-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
}

.stat-icon {
  width: 56px;
  height: 56px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.stat-icon svg {
  width: 28px;
  height: 28px;
}

.stat-content {
  flex: 1;
}

.stat-label {
  font-size: 14px;
  color: var(--text-secondary);
  margin-bottom: 4px;
}

.stat-value {
  font-size: 28px;
  font-weight: 700;
  color: var(--text-primary);
}

/* 智能体列表 */
.agents-section {
  background: var(--bg-primary);
  border-radius: 12px;
  border: 1px solid var(--border-color);
  padding: 24px;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.section-title {
  font-size: 18px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
}

.filter-tabs {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.filter-tab {
  padding: 8px 16px;
  background: transparent;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  color: var(--text-secondary);
  cursor: pointer;
  transition: all 0.2s;
}

.filter-tab:hover {
  background: var(--hover-bg);
  color: var(--text-primary);
}

.filter-tab.active {
  background: var(--accent-bg);
  color: var(--accent-color);
  font-weight: 600;
}

/* 智能体卡片网格 */
.agents-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 20px;
}

.agent-card {
  position: relative;
  padding: 20px;
  background: var(--bg-secondary);
  border-radius: 12px;
  border: 1px solid var(--border-color);
  cursor: pointer;
  transition: all 0.2s;
}

.agent-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.1);
  border-color: var(--accent-color);
}

.agent-card-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 16px;
}

.agent-avatar {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.agent-avatar svg {
  width: 24px;
  height: 24px;
}

.agent-status {
  padding: 4px 10px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 600;
  background: var(--bg-tertiary);
  color: var(--text-tertiary);
}

.agent-status.active {
  background: rgba(68, 227, 123, 0.1);
  color: #44e37b;
}

.agent-name {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 8px 0;
}

.agent-description {
  font-size: 14px;
  color: var(--text-secondary);
  margin: 0 0 16px 0;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.agent-meta {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 16px;
  border-top: 1px solid var(--border-color);
}

.agent-type {
  font-size: 12px;
  color: var(--text-tertiary);
}

.agent-usage {
  font-size: 12px;
  color: var(--accent-color);
  font-weight: 600;
}

.agent-actions {
  position: absolute;
  top: 20px;
  right: 20px;
  display: flex;
  gap: 8px;
  opacity: 0;
  transition: opacity 0.2s;
}

.agent-card:hover .agent-actions {
  opacity: 1;
}

.action-btn {
  width: 36px;
  height: 36px;
  border-radius: 8px;
  background: var(--bg-primary);
  border: 1px solid var(--border-color);
  color: var(--text-secondary);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
}

.action-btn:hover {
  background: var(--accent-bg);
  color: var(--accent-color);
  border-color: var(--accent-color);
}

.action-btn.danger:hover {
  background: rgba(244, 67, 54, 0.1);
  color: var(--danger-color);
  border-color: var(--danger-color);
}

.action-btn svg {
  width: 16px;
  height: 16px;
}

/* 空状态 */
.empty-state {
  text-align: center;
  padding: 60px 20px;
}

.empty-state svg {
  width: 80px;
  height: 80px;
  color: var(--text-tertiary);
  margin-bottom: 16px;
}

.empty-state h3 {
  font-size: 18px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 8px 0;
}

.empty-state p {
  font-size: 14px;
  color: var(--text-secondary);
  margin: 0 0 24px 0;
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
