<template>
  <div class="user-permission-management">
    <div class="permission-layout">
      <!-- 用户列表 -->
      <div class="users-panel">
        <div class="panel-header">
          <h3>用户列表</h3>
          <div class="search-container">
            <svg viewBox="0 0 24 24" fill="none" class="search-icon">
              <path d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
            <input v-model="userSearch" class="search-input" type="text" placeholder="搜索用户..." />
          </div>
	        </div>
	        <div class="users-list">
	          <div v-if="usersLoading" class="users-state">加载中...</div>
	          <div v-else-if="usersError" class="users-state error">{{ usersError }}</div>
	          <div v-else-if="filteredUsers.length === 0" class="users-state">暂无用户</div>
	          <div
	            v-else
	            v-for="user in filteredUsers"
	            :key="user.user_id"
	            class="user-item"
	            :class="{ active: selectedUserId === user.user_id, 'is-super-admin': user.is_superuser }"
	            @click="selectUser(user)"
	          >
	            <div class="user-avatar">
	              <svg viewBox="0 0 24 24" fill="none">
	                <path d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
	              </svg>
	            </div>
	            <div class="user-info">
	              <div class="user-name">{{ user.username }}</div>
	              <div class="user-meta">
	                <span v-if="user.is_superuser" class="badge badge-super-admin">超级管理员</span>
	                <span v-else-if="user.is_staff" class="badge badge-admin">管理员</span>
	                <span v-else class="badge badge-user">普通用户</span>
	                <span v-if="!user.is_active" class="badge badge-inactive">未激活</span>
	                <span
	                  v-if="!user.is_superuser && hasCachedUserModelCount(user.user_id)"
	                  class="badge badge-models"
	                  :title="`已分配 ${getCachedUserModelCount(user.user_id)} 个模型`"
	                >
	                  {{ getCachedUserModelCount(user.user_id) }} 模型
	                </span>
	              </div>
	            </div>
	          </div>
	        </div>
	      </div>

      <!-- 右侧内容面板 -->
      <div class="content-panel">
        <div v-if="!selectedUser" class="empty-selection">
          <svg viewBox="0 0 24 24" fill="none" class="empty-icon">
            <path d="M12 4.354a4 4 0 110 5.292M15 21H3v-1a6 6 0 0112 0v1zm0 0h6v-1a6 6 0 00-9-5.197M13 7a4 4 0 11-8 0 4 4 0 018 0z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
          <p>请选择一个用户查看详情</p>
        </div>

        <div v-else class="content-area">
          <!-- 用户信息头部 -->
          <div class="user-detail-header">
            <div class="user-detail-info">
              <div class="user-avatar large">
                <svg viewBox="0 0 24 24" fill="none">
                  <path d="M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                </svg>
              </div>
              <div>
                <h3>{{ selectedUser.username }}</h3>
                <p class="user-role-text">
                  <span v-if="selectedUser.is_superuser">超级管理员</span>
                  <span v-else-if="selectedUser.is_staff">管理员</span>
                  <span v-else>普通用户</span>
                </p>
                <div class="user-model-summary">
                  <div class="summary-label">可用模型</div>
                  <div v-if="allocationsLoading" class="summary-loading">加载中...</div>
                  <div v-else-if="usableModelPreview.length === 0" class="summary-empty">
                    <span v-if="selectedUser.is_superuser">全部可见模型（当前无可用模型）</span>
                    <span v-else>未分配</span>
                  </div>
                  <div v-else class="summary-tags">
                    <span
                      v-for="m in usableModelPreview"
                      :key="m.id"
                      class="model-tag"
                      :class="{ hidden: !m.is_visible }"
                      :title="m.is_visible ? m.provider : `${m.provider} · 已隐藏`"
                    >
                      {{ m.name }}<span v-if="!m.is_visible">（隐藏）</span>
                    </span>
                    <span v-if="usableModelRemainingCount > 0" class="model-tag more">
                      +{{ usableModelRemainingCount }}
                    </span>
                  </div>
                </div>
              </div>
            </div>
          </div>

          <!-- 标签页导航 -->
          <div class="tab-navigation">
            <button
              v-for="tab in tabs"
              :key="tab.key"
              :class="['tab-button', { active: activeTab === tab.key }]"
              @click="activeTab = tab.key"
            >
              <span class="tab-icon" v-html="tab.icon"></span>
              {{ tab.label }}
            </button>
          </div>

          <!-- 标签页内容 -->
          <div class="tab-content">
            <!-- 模型分配 -->
	            <div v-if="activeTab === 'models'" class="tab-pane">
	              <ModelAllocationTab
	                :user="selectedUser"
	                :available-models="availableModels"
	                v-model:selected-model-ids="selectedModelIds"
	                :is-saving="isSaving"
	                @save="saveAllocations"
	              />
	            </div>

            <!-- 用量统计 -->
            <div v-if="activeTab === 'usage'" class="tab-pane">
              <UsageTab
                :user="selectedUser"
                :usage-data="usageData"
                :usage-loading="usageLoading"
                :selected-days="selectedDays"
                @change-days="changeUsageDays"
              />
            </div>

            <!-- 知识库 -->
            <div v-if="activeTab === 'knowledge'" class="tab-pane">
              <KnowledgeTab
                :knowledge-bases="knowledgeBases"
                :loading="knowledgeLoading"
              />
            </div>
          </div>
        </div>
      </div>
    </div>

    <Toast v-if="toast.show" :message="toast.message" :type="toast.type" @close="hideToast" />
  </div>
</template>

<script setup>
import { ref, computed, onMounted, reactive } from 'vue'
import {
  getAdminUsers,
  getAdminUserModelAllocations,
  adminSetUserModels,
  getAdminUserTokenUsage,
  getAdminUserKnowledgeBases
} from '../api/index.js'
import Toast from './Toast.vue'
import ModelAllocationTab from './UserPermissionTabs/ModelAllocationTab.vue'
import UsageTab from './UserPermissionTabs/UsageTab.vue'
import KnowledgeTab from './UserPermissionTabs/KnowledgeTab.vue'

// 状态
const users = ref([])
const usersLoading = ref(false)
const usersError = ref('')
const userSearch = ref('')
const selectedUserId = ref(null)
const userModelCounts = reactive(new Map())
const availableModels = ref([])
const selectedModelIds = ref([])
const allocationsLoading = ref(false)
const isSaving = ref(false)
const toast = ref({ show: false, message: '', type: '' })
const activeTab = ref('models')
const usageData = ref(null)
const usageLoading = ref(false)
const selectedDays = ref(30)
const knowledgeBases = ref([])
const knowledgeLoading = ref(false)

// 标签页配置
const tabs = [
  {
    key: 'models',
    label: '模型分配',
    icon: '<svg viewBox="0 0 24 24" fill="none" width="16" height="16"><path d="M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
  },
  {
    key: 'usage',
    label: '用量统计',
    icon: '<svg viewBox="0 0 24 24" fill="none" width="16" height="16"><path d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
  },
  {
    key: 'knowledge',
    label: '知识库',
    icon: '<svg viewBox="0 0 24 24" fill="none" width="16" height="16"><path d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
  }
]

// 计算属性
const filteredUsers = computed(() => {
  if (!userSearch.value) return users.value
  const query = userSearch.value.toLowerCase().trim()
  return users.value.filter(u =>
    (u.username || '').toLowerCase().includes(query)
  )
})

const selectedUser = computed(() => {
  return users.value.find(u => u.user_id === selectedUserId.value)
})

const usableModels = computed(() => {
  if (!selectedUser.value) return []
  const models = availableModels.value || []
  if (selectedUser.value.is_superuser) {
    return models.filter(m => m.is_visible)
  }
  const selectedSet = new Set((selectedModelIds.value || []).map(String))
  return models.filter(m => selectedSet.has(String(m.id)))
})

const usableModelPreview = computed(() => usableModels.value.slice(0, 10))
const usableModelRemainingCount = computed(() => Math.max(0, usableModels.value.length - usableModelPreview.value.length))

const hasCachedUserModelCount = (userId) => userModelCounts.has(userId)
const getCachedUserModelCount = (userId) => userModelCounts.get(userId) ?? 0

const selectUser = async (user) => {
  selectedUserId.value = user.user_id
  activeTab.value = 'models'
  
  // 超级管理员不需要加载模型分配
  if (!user.is_superuser) {
    await loadUserAllocations(user.user_id)
  }
  
  loadUsageData(user.user_id)
  loadKnowledgeBases()
}

const loadUserAllocations = async (userId) => {
  allocationsLoading.value = true
  try {
    availableModels.value = []
    selectedModelIds.value = []
    const data = await getAdminUserModelAllocations(userId)

    // 获取已分配的模型 ID 列表
    const allocatedIds = new Set((data.allocated_models || []).map(m => m.model_id))

    // 显示所有模型，包括隐藏的模型
    // 后端返回的模型主键字段历史上可能是 `id` 或 `model_id`，这里做兼容处理
    availableModels.value = (data.available_models || [])
      .map(m => ({
        ...m,
        id: m.id ?? m.model_id,  // 统一使用 id 字段
        allocated: allocatedIds.has(m.id ?? m.model_id)
      }))

    // 设置已选中的模型 ID
    selectedModelIds.value = (data.available_models || [])
      .filter(m => allocatedIds.has(m.id ?? m.model_id))
      .map(m => m.id ?? m.model_id)

    userModelCounts.set(userId, selectedModelIds.value.length)
  } catch (error) {
    console.error('加载用户模型分配失败:', error)
    showToast('加载用户模型分配失败', 'error')
  } finally {
    allocationsLoading.value = false
  }
}

const loadUsageData = async (userId) => {
  usageLoading.value = true
  try {
    usageData.value = await getAdminUserTokenUsage(userId, selectedDays.value)
  } catch (error) {
    console.error('加载用量统计失败:', error)
    showToast('加载用量统计失败', 'error')
  } finally {
    usageLoading.value = false
  }
}

const loadKnowledgeBases = async () => {
  knowledgeLoading.value = true
  try {
    const data = await getAdminUserKnowledgeBases()
    knowledgeBases.value = data.knowledge_bases || []
  } catch (error) {
    console.error('加载知识库失败:', error)
    showToast('加载知识库失败', 'error')
  } finally {
    knowledgeLoading.value = false
  }
}

const changeUsageDays = (days) => {
  selectedDays.value = days
  if (selectedUser.value) {
    loadUsageData(selectedUser.value.user_id)
  }
}

const saveAllocations = async () => {
  if (!selectedUser.value || isSaving.value) return

  isSaving.value = true
  try {
    await adminSetUserModels(selectedUser.value.user_id, selectedModelIds.value)
    showToast('保存成功', 'success')
    await loadUserAllocations(selectedUser.value.user_id)
    
    // 触发全局事件，通知聊天界面和模型配置界面刷新模型列表
    window.dispatchEvent(new CustomEvent('model-catalog-updated'))
  } catch (error) {
    console.error('保存失败:', error)
    showToast('保存失败: ' + (error.response?.data?.error || error.message), 'error')
  } finally {
    isSaving.value = false
  }
}

const loadUsers = async () => {
  usersLoading.value = true
  usersError.value = ''
  try {
    const data = await getAdminUsers()
    const list = data?.results ?? data
    users.value = Array.isArray(list) ? list : []
    
    // 为所有非超级管理员用户预加载模型数量
    for (const user of users.value) {
      if (!user.is_superuser) {
        try {
          const allocData = await getAdminUserModelAllocations(user.user_id)
          const allocatedCount = (allocData.allocated_models || []).length
          userModelCounts.set(user.user_id, allocatedCount)
        } catch (error) {
          console.error(`加载用户 ${user.username} 的模型数量失败:`, error)
        }
      }
    }
  } catch (error) {
    console.error('加载用户列表失败:', error)
    showToast('加载用户列表失败', 'error')
    usersError.value = '加载用户列表失败'
  } finally {
    usersLoading.value = false
  }
}

const showToast = (message, type = 'info') => {
  toast.value = { show: true, message, type }
}

const hideToast = () => {
  toast.value.show = false
}

onMounted(() => {
  loadUsers()
})
</script>

<style scoped>
.user-permission-management {
  display: flex;
  flex-direction: column;
  height: 100%;
  overflow: hidden;
}

.permission-layout {
  display: flex;
  flex: 1;
  overflow: hidden;
}

/* 用户列表面板 */
.users-panel {
  width: 280px;
  background: var(--bg-secondary);
  border-right: 1px solid var(--border-color);
  display: flex;
  flex-direction: column;
}

.panel-header {
  padding: 20px;
  border-bottom: 1px solid var(--border-color);
}

.panel-header h3 {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 16px 0;
}

.search-container {
  position: relative;
}

.search-icon {
  position: absolute;
  left: 10px;
  top: 50%;
  transform: translateY(-50%);
  width: 16px;
  height: 16px;
  color: var(--text-tertiary);
  pointer-events: none;
}

.search-input {
  width: 100%;
  padding: 8px 8px 8px 36px;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  background: var(--bg-primary);
  color: var(--text-primary);
  font-size: 14px;
  outline: none;
}

.search-input:focus {
  border-color: var(--accent-color);
}

.users-list {
  flex: 1;
  overflow-y: auto;
}

.users-state {
  padding: 16px 20px;
  color: var(--text-tertiary);
  font-size: 13px;
}

.users-state.error {
  color: #ef4444;
}

.user-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px 20px;
  cursor: pointer;
  transition: all 0.2s;
  border-bottom: 1px solid var(--border-color);
}

.user-item:hover {
  background: var(--hover-bg);
}

.user-item.active {
  background: rgba(var(--accent-rgb), 0.1);
  border-left: 3px solid var(--accent-color);
}

.user-avatar {
  width: 40px;
  height: 40px;
  background: var(--accent-bg);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.user-avatar svg {
  width: 20px;
  height: 20px;
  color: var(--accent-color);
}

.user-avatar.large {
  width: 56px;
  height: 56px;
}

.user-avatar.large svg {
  width: 28px;
  height: 28px;
}

.user-info {
  flex: 1;
  min-width: 0;
}

.user-name {
  font-size: 14px;
  font-weight: 500;
  color: var(--text-primary);
  margin-bottom: 4px;
}

.user-meta {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
}

.badge {
  font-size: 11px;
  padding: 2px 8px;
  border-radius: 4px;
  font-weight: 500;
}

.badge-super-admin {
  background: linear-gradient(135deg, #FFD700, #FFA500);
  color: #fff;
}

.badge-admin {
  background: var(--accent-bg);
  color: var(--accent-color);
}

.badge-user {
  background: var(--bg-tertiary);
  color: var(--text-secondary);
}

.badge-inactive {
  background: rgba(239, 68, 68, 0.1);
  color: #ef4444;
}

.badge-models {
  background: rgba(var(--accent-rgb), 0.12);
  color: var(--accent-color);
}

/* 内容面板 */
.content-panel {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.empty-selection {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: var(--text-tertiary);
}

.empty-icon {
  width: 80px;
  height: 80px;
  margin-bottom: 20px;
}

.content-area {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

/* 用户详情头部 */
.user-detail-header {
  padding: 24px 32px 16px;
  background: var(--bg-secondary);
  border-bottom: 1px solid var(--border-color);
}

.user-detail-info {
  display: flex;
  align-items: center;
  gap: 16px;
}

.user-detail-info h3 {
  font-size: 20px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 4px 0;
}

.user-role-text {
  font-size: 14px;
  color: var(--text-secondary);
  margin: 0;
}

.user-model-summary {
  margin-top: 10px;
  display: flex;
  gap: 10px;
  align-items: flex-start;
  flex-wrap: wrap;
}

.summary-label {
  font-size: 12px;
  color: var(--text-tertiary);
  padding-top: 2px;
  white-space: nowrap;
}

.summary-loading,
.summary-empty {
  font-size: 12px;
  color: var(--text-tertiary);
}

.summary-tags {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
}

.model-tag {
  font-size: 12px;
  padding: 2px 8px;
  border-radius: 999px;
  background: var(--bg-tertiary);
  color: var(--text-secondary);
  border: 1px solid var(--border-color);
  max-width: 260px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.model-tag.hidden {
  background: rgba(239, 68, 68, 0.08);
  border-color: rgba(239, 68, 68, 0.25);
  color: #ef4444;
}

.model-tag.more {
  background: rgba(var(--accent-rgb), 0.12);
  border-color: rgba(var(--accent-rgb), 0.25);
  color: var(--accent-color);
}

/* 标签页导航 */
.tab-navigation {
  display: flex;
  gap: 8px;
  padding: 16px 32px 0;
  background: var(--bg-secondary);
  border-bottom: 1px solid var(--border-color);
}

.tab-button {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 20px;
  border: none;
  background: transparent;
  color: var(--text-secondary);
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  border-bottom: 2px solid transparent;
  transition: all 0.2s;
}

.tab-button:hover {
  color: var(--text-primary);
}

.tab-button.active {
  color: var(--accent-color);
  border-bottom-color: var(--accent-color);
}

.tab-icon {
  display: flex;
  align-items: center;
}

.tab-icon :deep(svg) {
  width: 18px;
  height: 18px;
}

/* 标签页内容 */
.tab-content {
  flex: 1;
  overflow-y: auto;
  padding: 24px 32px;
}

.tab-pane {
  height: 100%;
}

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
