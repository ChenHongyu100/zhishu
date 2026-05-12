<template>
  <div class="settings-overlay" @click="handleOverlayClick">
    <div class="settings-modal" @click.stop>
      <!-- 头部 -->
      <div class="settings-header">
        <h2 class="settings-title">{{ t('settings.title') }}</h2>
        <button @click="$emit('close')" class="close-btn">
          <svg viewBox="0 0 24 24" fill="none">
            <path d="M18 6L6 18M6 6l12 12" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
          </svg>
        </button>
      </div>

      <!-- 内容区 -->
      <div class="settings-content">
        <!-- 左侧菜单 -->
        <div class="settings-sidebar">
          <div 
            v-for="item in menuItems" 
            :key="item.id"
            class="menu-item"
            :class="{ active: activeMenu === item.id }"
            @click="activeMenu = item.id"
          >
            <svg viewBox="0 0 24 24" fill="none" class="menu-icon">
              <path :d="item.icon" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
            <span>{{ t(`settings.${item.id}`) }}</span>
          </div>
        </div>

        <!-- 右侧内容 -->
        <div class="settings-main">
          <!-- 通用设置 -->
          <div v-if="activeMenu === 'general'" class="settings-section">
            <h3 class="section-title">{{ t('settings.theme') }}</h3>
            <div class="theme-options">
              <div 
                v-for="theme in themes" 
                :key="theme.id"
                class="theme-card"
                :class="{ active: selectedTheme === theme.id }"
                @click="selectTheme(theme.id)"
              >
                <svg viewBox="0 0 24 24" fill="none" class="theme-icon">
                  <path :d="theme.icon" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                </svg>
                <span class="theme-label">{{ t(`settings.theme.${theme.id}`) }}</span>
              </div>
            </div>

            <h3 class="section-title">{{ t('settings.themeColor') }}</h3>
            <div class="accent-picker">
              <div class="accent-swatches">
                <button
                  v-for="color in accentPresets"
                  :key="color"
                  type="button"
                  class="accent-swatch"
                  :class="{ active: selectedAccent === color }"
                  :style="{ background: color }"
                  @click="selectAccent(color)"
                  :title="color"
                />
              </div>
              <div class="accent-custom">
                <input
                  class="accent-color-input"
                  type="color"
                  v-model="customAccent"
                  @input="selectAccent(customAccent)"
                />
                <span class="accent-hex">{{ selectedAccent }}</span>
              </div>
            </div>

            <h3 class="section-title">{{ t('settings.language') }}</h3>
            <div class="language-selector">
              <select v-model="selectedLanguage" class="language-select">
                <option value="auto">{{ t('settings.language.auto') }}</option>
                <option value="zh-CN">{{ t('settings.language.zhCN') }}</option>
                <option value="zh-TW">{{ t('settings.language.zhTW') }}</option>
                <option value="en">{{ t('settings.language.en') }}</option>
              </select>
            </div>
          </div>

          <!-- 账号管理 -->
          <div v-if="activeMenu === 'account'" class="settings-section">
            <h3 class="section-title">{{ t('账号信息') }}</h3>
            <div class="account-info">
              <div class="info-item">
                <label>{{ t('用户名') }}</label>
                <div class="info-value info-value-row">
                  <span class="info-value-text">{{ currentUser?.username || t('未设置') }}</span>
                  <span v-if="currentUser?.is_superuser" class="tag tag-super">{{ t('超级管理员') }}</span>
                  <span v-else-if="currentUser?.is_staff" class="tag tag-admin">{{ t('管理员') }}</span>
                </div>
              </div>
              <div class="info-item">
                <label>{{ t('密码') }}</label>
                <div class="info-value password-row">
                  <span class="info-value-text">{{ showPassword ? passwordPlaceholder : '********' }}</span>
                  <button
                    type="button"
                    class="password-toggle"
                    :title="showPassword ? t('隐藏提示') : t('显示提示')"
                    @click="showPassword = !showPassword"
                  >
                    <svg v-if="!showPassword" viewBox="0 0 24 24" fill="none">
                      <path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                      <path d="M12 15a3 3 0 100-6 3 3 0 000 6z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                    </svg>
                    <svg v-else viewBox="0 0 24 24" fill="none">
                      <path d="M3 3l18 18" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                      <path d="M10.584 10.587A2 2 0 0012 14a2 2 0 001.414-.586" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                      <path d="M9.88 5.08A10.25 10.25 0 0112 5c6.5 0 10 7 10 7a17.3 17.3 0 01-3.218 4.43" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                      <path d="M6.228 6.228C3.516 8.232 2 12 2 12s3.5 7 10 7c1.03 0 1.99-.175 2.88-.49" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                    </svg>
                  </button>
                </div>
              </div>
            </div>
          </div>

          <!-- 权限管理（仅超级管理员可见） -->
          <div v-if="activeMenu === 'permissions' && isSuperAdmin" class="settings-section">
            <h3 class="section-title">{{ t('权限管理') }}</h3>
            <div class="permissions-toolbar">
              <input
                v-model="usersQuery"
                class="permissions-search"
                type="text"
                :placeholder="t('搜索用户名...')"
              />
              <button class="action-btn" :disabled="usersLoading" @click="loadUsers">
                <span>{{ usersLoading ? t('加载中...') : t('刷新') }}</span>
              </button>
            </div>

            <div v-if="usersError" class="permissions-error">{{ usersError }}</div>

            <div class="permissions-list">
              <div v-if="usersLoading" class="permissions-empty">{{ t('正在加载用户列表...') }}</div>
              <div v-else-if="filteredUsers.length === 0" class="permissions-empty">{{ t('暂无用户') }}</div>
              <div
                v-else
                v-for="u in filteredUsers"
                :key="u.user_id"
                class="permissions-row"
              >
                <div class="permissions-user">
                  <div class="permissions-username">{{ u.username }}</div>
                  <div class="permissions-tags">
                    <span v-if="u.is_superuser" class="tag tag-super">{{ t('超级管理员') }}</span>
                    <span v-else-if="u.is_staff" class="tag tag-admin">{{ t('管理员') }}</span>
                    <span v-else class="tag tag-user">{{ t('普通用户') }}</span>
                  </div>
                </div>
                <div class="permissions-actions">
                  <template v-if="!u.is_superuser || (u.is_superuser && u.username !== 'caihd' && u.username !== 'admin')">
                    <button
                      v-if="!u.is_staff && !u.is_superuser"
                      class="action-btn permissions-btn"
                      @click="handleGrantAdmin(u)"
                    >
                      {{ t('设为管理员') }}
                    </button>
                    <button
                      v-else-if="u.is_staff && !u.is_superuser"
                      class="action-btn danger permissions-btn"
                      @click="handleRevokeAdmin(u)"
                    >
                      {{ t('取消管理员') }}
                    </button>

                    <button
                      v-if="u.is_superuser"
                      class="action-btn danger permissions-btn"
                      @click="handleRevokeSuperAdmin(u)"
                    >
                      {{ t('取消超级管理员') }}
                    </button>

                  </template>
                </div>
              </div>
            </div>
          </div>

          <!-- 模型分配弹出面板 -->
          <div v-if="showModelPanel" class="model-panel-overlay" @click.self="closeModelPanel">
            <div class="model-panel">
              <div class="model-panel-header">
                <h4 class="model-panel-title">{{ t('模型分配标题', { username: selectedUserForModel?.username }) }}</h4>
                <button class="model-panel-close" @click="closeModelPanel">×</button>
              </div>
              <div class="model-panel-content">
                <div v-if="loadingModelsForUser" class="model-panel-loading">{{ t('正在加载模型列表...') }}</div>
                <div v-else-if="modelError" class="permissions-error">{{ modelError }}</div>
	                <div v-else-if="modelsForUser.length > 0" class="model-list-grid">
	                  <div
	                    v-for="model in modelsForUser"
	                    :key="model.id"
	                    :class="['model-item', { allocated: model.allocated }]"
	                    @click="toggleUserModel(model)"
	                  >
	                    <div class="model-item-main">
	                      <div class="model-item-icon" aria-hidden="true">
	                        <ModelLogo :icon="model.icon || model.provider || 'custom'" :model-id="model.id" />
	                      </div>
	                      <div class="model-item-info">
	                        <div class="model-item-name">{{ model.name }}</div>
	                        <div class="model-item-meta">
	                          <span class="tag">{{ model.provider }}</span>
	                          <span class="tag tag-id">{{ model.id }}</span>
	                        </div>
	                      </div>
	                    </div>
	                    <div class="model-item-check">
	                      <span v-if="model.allocated" class="check-icon">✓</span>
	                    </div>
	                  </div>
	                </div>
                <div v-else class="model-panel-empty">暂无可用模型</div>
              </div>
            </div>
          </div>

          <!-- 服务协议 -->
          <div v-if="activeMenu === 'terms'" class="settings-section">
            <h3 class="section-title">服务协议</h3>
            <div class="terms-content">
              <p>知枢用户服务协议</p>
              <p class="terms-text">
                欢迎使用知枢服务。请您仔细阅读本协议的全部内容，特别是免除或限制责任的条款。
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, ref, onMounted, watch } from 'vue'
import { useTheme } from '../composables/useTheme'
import { useLanguage } from '../composables/useLanguage'
import ModelLogo from './ModelLogo.vue'
import {
  getAdminUsers,
  setUserRoles,
  getAdminUserModelAllocations,
  adminAssignModelToUser,
  adminRevokeModelFromUser
} from '../api/index.js'

const props = defineProps({
  currentUser: Object
})

const emit = defineEmits(['close', 'theme-change', 'language-change'])

const { currentTheme, currentAccentColor, setTheme, setAccentColor } = useTheme()
const { currentLanguage, setLanguage, t } = useLanguage()

const activeMenu = ref('general')
const selectedTheme = ref(currentTheme.value)
const selectedAccent = ref(currentAccentColor.value)
const customAccent = ref(currentAccentColor.value)
const selectedLanguage = ref(currentLanguage.value)

const isSuperAdmin = computed(() => {
  return props.currentUser?.is_superuser || false
})

const usersLoading = ref(false)
const usersError = ref('')
const usersQuery = ref('')
const users = ref([])

const showPassword = ref(false)
const passwordPlaceholder = '（出于安全原因，密码无法展示）'

const accentPresets = [
  '#667eea',
  '#3b82f6',
  '#06b6d4',
  '#10b981',
  '#f59e0b',
  '#f97316',
  '#ef4444',
  '#a855f7'
]

  const baseMenuItems = [
  {
    id: 'general',
    icon: 'M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z M15 12a3 3 0 11-6 0 3 3 0 016 0z'
  },
  {
    id: 'account',
    icon: 'M16 7a4 4 0 11-8 0 4 4 0 018 0zM12 14a7 7 0 00-7 7h14a7 7 0 00-7-7z'
  },
  {
    id: 'permissions',
    icon: 'M12 2l7 4v6c0 5-3 9-7 10-4-1-7-5-7-10V6l7-4z'
  },
  {
    id: 'terms',
    icon: 'M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z'
  }
]

const menuItems = computed(() => {
  if (isSuperAdmin.value) return baseMenuItems
  return baseMenuItems.filter(item => item.id !== 'permissions')
})

const themes = [
  {
    id: 'light',
    icon: 'M12 3v1m0 16v1m9-9h-1M4 12H3m15.364 6.364l-.707-.707M6.343 6.343l-.707-.707m12.728 0l-.707.707M6.343 17.657l-.707.707M16 12a4 4 0 11-8 0 4 4 0 018 0z'
  },
  {
    id: 'dark',
    icon: 'M20.354 15.354A9 9 0 018.646 3.646 9.003 9.003 0 0012 21a9.003 9.003 0 008.354-5.646z'
  },
  {
    id: 'system',
    icon: 'M9.75 17L9 20l-1 1h8l-1-1-.75-3M3 13h18M5 17h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z'
  }
]

const selectTheme = (themeId) => {
  selectedTheme.value = themeId
  setTheme(themeId)
  emit('theme-change', themeId)
}

const selectAccent = (hex) => {
  selectedAccent.value = hex
  customAccent.value = hex
  setAccentColor(hex)
}

// 监听语言变化
watch(selectedLanguage, (newLang) => {
  setLanguage(newLang)
  emit('language-change', newLang)
})

watch(activeMenu, async (newMenu) => {
  if (newMenu !== 'permissions') return
  if (!isSuperAdmin.value) return
  await loadUsers()
})

onMounted(() => {
  selectedTheme.value = currentTheme.value
  selectedAccent.value = currentAccentColor.value
  customAccent.value = currentAccentColor.value
  selectedLanguage.value = currentLanguage.value
})

const loadUsers = async () => {
  usersLoading.value = true
  usersError.value = ''
  try {
    const data = await getAdminUsers()
    users.value = data?.results || data || []
  } catch (e) {
    console.error(e)
    usersError.value = '加载用户列表失败'
  } finally {
    usersLoading.value = false
  }
}

const filteredUsers = computed(() => {
  const query = usersQuery.value.trim().toLowerCase()
  if (!query) return users.value
  return users.value.filter(u => (u.username || '').toLowerCase().includes(query))
})

const handleGrantAdmin = async (user) => {
  if (!user?.user_id) return
  if (user.is_superuser) return
  if (user.is_staff) return

  if (!confirm(`确定要将「${user.username}」设为管理员吗？`)) return

  try {
    const updated = await setUserRoles(user.user_id, { is_staff: true })
    user.is_staff = updated.is_staff
    user.is_superuser = updated.is_superuser
  } catch (e) {
    console.error(e)
    alert(t('授权失败，请稍后重试'))
  }
}

const handleRevokeAdmin = async (user) => {
  if (!user?.user_id) return
  if (user.is_superuser) return
  if (!user.is_staff || user.is_superuser) return

  if (!confirm(`确定要取消「${user.username}」的管理员权限吗？`)) return

  try {
    const updated = await setUserRoles(user.user_id, { is_staff: false })
    user.is_staff = updated.is_staff
    user.is_superuser = updated.is_superuser
  } catch (e) {
    console.error(e)
    alert(t('取消失败，请稍后重试'))
  }
}

const handleRevokeSuperAdmin = async (user) => {
  if (!user?.user_id) return
  if (user.username === 'caihd' || user.username === 'admin') return
  if (!user.is_superuser) return

  if (!confirm(`确定要取消「${user.username}」的超级管理员权限吗？`)) return

  try {
    const updated = await setUserRoles(user.user_id, { is_superuser: false })
    user.is_staff = updated.is_staff
    user.is_superuser = updated.is_superuser
  } catch (e) {
    console.error(e)
    alert(t('取消失败，请稍后重试'))
  }
}

// ==================== 用户模型分配相关 ====================

const showModelPanel = ref(false)
const selectedUserForModel = ref(null)
const loadingModelsForUser = ref(false)
const modelError = ref('')
const modelsForUser = ref([])
const updatingModelId = ref(null)

const openModelAllocation = async (user) => {
  if (!user?.user_id) return

  selectedUserForModel.value = user
  showModelPanel.value = true
  loadingModelsForUser.value = true
  modelError.value = ''

  try {
    const data = await getAdminUserModelAllocations(user.user_id)
    modelsForUser.value = data?.available_models || []
  } catch (e) {
    console.error(e)
    modelError.value = '加载模型列表失败'
  } finally {
    loadingModelsForUser.value = false
  }
}

const closeModelPanel = () => {
  showModelPanel.value = false
  selectedUserForModel.value = null
  modelsForUser.value = []
  modelError.value = ''
}

const toggleUserModel = async (model) => {
  if (!selectedUserForModel.value?.user_id || !model?.id) return
  if (updatingModelId.value === model.id) return

  updatingModelId.value = model.id
  const previousState = model.allocated

  try {
    if (previousState) {
      await adminRevokeModelFromUser(selectedUserForModel.value.user_id, model.id)
      model.allocated = false
    } else {
      await adminAssignModelToUser(selectedUserForModel.value.user_id, model.id)
      model.allocated = true
    }
    // 触发模型目录更新事件，同步刷新模型列表
    window.dispatchEvent(new Event('model-catalog-updated'))
  } catch (e) {
    console.error(e)
    model.allocated = previousState
    alert(t('操作失败，请稍后重试'))
  } finally {
    updatingModelId.value = null
  }
}


const handleOverlayClick = () => {
  emit('close')
}

</script>

<style scoped>
.settings-overlay {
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
  backdrop-filter: blur(4px);
}

.settings-modal {
  width: 90%;
  max-width: 900px;
  height: 80vh;
  max-height: 600px;
  background: var(--bg-primary);
  border-radius: 16px;
  box-shadow: 0 20px 60px var(--shadow);
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.settings-header {
  padding: 24px 32px;
  border-bottom: 1px solid var(--border-color);
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.settings-title {
  font-size: 20px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
}

.close-btn {
  width: 32px;
  height: 32px;
  border: none;
  background: var(--bg-secondary);
  border-radius: 8px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--text-secondary);
  transition: all 0.2s;
}

.close-btn:hover {
  background: var(--hover-bg);
  color: var(--text-primary);
}

.close-btn svg {
  width: 18px;
  height: 18px;
}

.settings-content {
  flex: 1;
  display: flex;
  overflow: hidden;
}

.settings-sidebar {
  width: 200px;
  background: var(--bg-tertiary);
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 4px;
  border-right: 1px solid var(--border-color);
}

.menu-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 16px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
  color: var(--text-secondary);
  font-size: 14px;
}

.menu-item:hover {
  background: var(--hover-bg);
}

.menu-item.active {
  background: var(--bg-primary);
  color: var(--accent-color);
  box-shadow: 0 2px 8px var(--shadow);
}

.menu-icon {
  width: 20px;
  height: 20px;
  flex-shrink: 0;
}

.settings-main {
  flex: 1;
  padding: 32px;
  overflow-y: auto;
}

.settings-section {
  max-width: 600px;
}

.section-title {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 16px 0;
}

.theme-options {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
  margin-bottom: 32px;
}

.theme-card {
  padding: 24px;
  border: 2px solid var(--border-color);
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.2s;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  background: var(--bg-primary);
}

.theme-card:hover {
  border-color: var(--accent-color);
  background: var(--accent-bg);
}

.theme-card.active {
  border-color: var(--accent-color);
  background: var(--accent-bg);
  box-shadow: 0 4px 12px var(--focus-ring);
}

.theme-icon {
  width: 32px;
  height: 32px;
  color: var(--text-secondary);
}

.theme-card.active .theme-icon {
  color: var(--accent-color);
}

.theme-label {
  font-size: 14px;
  color: var(--text-secondary);
  font-weight: 500;
}

.theme-card.active .theme-label {
  color: var(--accent-color);
}

.accent-picker {
  margin-bottom: 32px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.accent-swatches {
  display: grid;
  grid-template-columns: repeat(8, 1fr);
  gap: 10px;
  max-width: 360px;
}

.accent-swatch {
  width: 100%;
  aspect-ratio: 1 / 1;
  border-radius: 10px;
  border: 2px solid var(--border-color);
  cursor: pointer;
  transition: transform 0.15s ease, border-color 0.15s ease;
}

.accent-swatch:hover {
  transform: translateY(-1px);
  border-color: var(--accent-color);
}

.accent-swatch.active {
  border-color: var(--accent-color);
  box-shadow: 0 0 0 3px var(--focus-ring);
}

.accent-custom {
  display: flex;
  align-items: center;
  gap: 10px;
}

.accent-color-input {
  width: 44px;
  height: 34px;
  padding: 0;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  background: var(--bg-primary);
  cursor: pointer;
}

.accent-hex {
  font-size: 13px;
  color: var(--text-secondary);
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, 'Liberation Mono', 'Courier New', monospace;
}

.language-selector {
  margin-bottom: 32px;
}

.language-select {
  width: 100%;
  max-width: 300px;
  padding: 12px 16px;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  font-size: 14px;
  color: var(--text-primary);
  background: var(--bg-primary);
  cursor: pointer;
  transition: all 0.2s;
}

.language-select:hover {
  border-color: var(--accent-color);
}

.language-select:focus {
  outline: none;
  border-color: var(--accent-color);
  box-shadow: 0 0 0 3px var(--focus-ring);
}

.account-info {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.info-item {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.info-item label {
  font-size: 13px;
  color: var(--text-tertiary);
  font-weight: 500;
}

.info-value {
  font-size: 15px;
  color: var(--text-primary);
  padding: 12px 16px;
  background: var(--bg-secondary);
  border-radius: 8px;
}

.info-value-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.info-value-text {
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.password-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}

.password-toggle {
  width: 34px;
  height: 34px;
  border-radius: 10px;
  border: 1px solid var(--border-color);
  background: var(--bg-primary);
  color: var(--text-secondary);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  flex-shrink: 0;
  transition: all 0.2s;
}

.password-toggle:hover {
  border-color: var(--accent-color);
  background: var(--accent-bg);
  color: var(--accent-color);
}

.password-toggle svg {
  width: 18px;
  height: 18px;
}

.permissions-toolbar {
  display: flex;
  gap: 12px;
  align-items: center;
  margin-bottom: 16px;
}

.permissions-search {
  flex: 1;
  padding: 12px 14px;
  border: 1px solid var(--border-color);
  border-radius: 10px;
  background: var(--bg-primary);
  color: var(--text-primary);
  font-size: 14px;
}

.permissions-search:focus {
  outline: none;
  border-color: var(--accent-color);
  box-shadow: 0 0 0 3px var(--focus-ring);
}

.permissions-error {
  color: var(--error-color, #ef4444);
  background: color-mix(in srgb, var(--error-color, #ef4444) 12%, transparent);
  border: 1px solid color-mix(in srgb, var(--error-color, #ef4444) 30%, transparent);
  padding: 10px 12px;
  border-radius: 10px;
  margin-bottom: 12px;
  font-size: 13px;
}

.permissions-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.permissions-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 12px 14px;
  border: 1px solid var(--border-color);
  border-radius: 12px;
  background: var(--bg-primary);
}

.permissions-user {
  display: flex;
  flex-direction: column;
  gap: 6px;
  min-width: 0;
}

.permissions-username {
  font-weight: 600;
  color: var(--text-primary);
  font-size: 14px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.permissions-tags {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.tag {
  display: inline-flex;
  align-items: center;
  padding: 3px 8px;
  border-radius: 999px;
  font-size: 12px;
  border: 1px solid var(--border-color);
  color: var(--text-secondary);
  background: var(--bg-secondary);
}

.tag-super {
  color: var(--accent-color);
  border-color: color-mix(in srgb, var(--accent-color) 40%, var(--border-color));
  background: color-mix(in srgb, var(--accent-color) 16%, transparent);
}

.tag-admin {
  color: var(--accent-color);
  border-color: color-mix(in srgb, var(--accent-color) 32%, var(--border-color));
  background: color-mix(in srgb, var(--accent-color) 10%, transparent);
}

.tag-user {
  color: var(--text-secondary);
}

.permissions-actions {
  flex-shrink: 0;
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
  justify-content: flex-end;
  max-width: 360px;
}

.permissions-btn {
  padding: 10px 12px;
  font-size: 12px;
  border-radius: 10px;
  gap: 8px;
  white-space: nowrap;
}

.permissions-row {
  align-items: flex-start;
}

.permissions-user {
  padding-top: 2px;
}

.permissions-actions .action-btn {
  min-width: 120px;
  justify-content: center;
}

.permissions-actions .action-btn:disabled {
  opacity: 0.55;
  cursor: not-allowed;
}

.permissions-actions .action-btn:disabled:hover {
  border-color: var(--border-color);
  background: var(--bg-primary);
  color: var(--text-primary);
}

.permissions-row {
  gap: 16px;
}

@media (max-width: 640px) {
  .permissions-row {
    flex-direction: column;
  }

  .permissions-actions {
    width: 100%;
    max-width: none;
    justify-content: flex-start;
  }

  .permissions-actions .action-btn {
    flex: 1;
    min-width: 0;
  }
}

.permissions-empty {
  padding: 18px 12px;
  text-align: center;
  color: var(--text-tertiary);
  font-size: 13px;
}

.data-actions {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.action-btn {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px 20px;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  background: var(--bg-primary);
  cursor: pointer;
  transition: all 0.2s;
  font-size: 14px;
  color: var(--text-primary);
  font-family: inherit;
}

.action-btn:hover {
  border-color: var(--accent-color);
  background: var(--accent-bg);
  color: var(--accent-color);
}

.action-btn svg {
  width: 20px;
  height: 20px;
}

.terms-content {
  line-height: 1.8;
}

.terms-content p {
  margin: 0 0 16px 0;
  color: var(--text-primary);
}

.terms-text {
  color: var(--text-secondary);
  font-size: 14px;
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

/* ==================== 模型分配弹出面板样式 ==================== */

.model-btn {
  background: var(--accent-bg);
  border-color: var(--accent-color);
  color: var(--accent-color);
}

.model-btn:hover {
  background: var(--accent-color);
  color: white;
}

.model-panel-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.6);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1001;
  animation: fadeIn 0.2s ease;
}

@keyframes fadeIn {
  from { opacity: 0; }
  to { opacity: 1; }
}

.model-panel {
  width: 500px;
  max-width: 90vw;
  max-height: 70vh;
  background: var(--bg-primary);
  border-radius: 16px;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
  display: flex;
  flex-direction: column;
  animation: slideUp 0.3s ease;
}

@keyframes slideUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.model-panel-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 20px 24px;
  border-bottom: 1px solid var(--border-color);
}

.model-panel-title {
  margin: 0;
  font-size: 18px;
  font-weight: 600;
  color: var(--text-primary);
}

.model-panel-close {
  width: 32px;
  height: 32px;
  border: none;
  background: transparent;
  color: var(--text-secondary);
  font-size: 24px;
  cursor: pointer;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
}

.model-panel-close:hover {
  background: var(--hover-bg);
  color: var(--text-primary);
}

.model-panel-content {
  padding: 20px 24px;
  overflow-y: auto;
  max-height: calc(70vh - 80px);
}

.model-panel-loading,
.model-panel-empty {
  padding: 40px 20px;
  text-align: center;
  color: var(--text-secondary);
}

.model-list-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 12px;
}

.model-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 14px 16px;
  border: 2px solid var(--border-color);
  border-radius: 12px;
  background: var(--bg-secondary);
  cursor: pointer;
  transition: all 0.2s;
}

.model-item:hover {
  border-color: var(--accent-color);
  background: var(--hover-bg);
}

.model-item.allocated {
  border-color: var(--accent-color);
  background: var(--accent-bg);
}

.model-item-main {
  display: flex;
  align-items: center;
  gap: 12px;
  flex: 1;
  min-width: 0;
}

.model-item-icon {
  font-size: 24px;
  flex-shrink: 0;
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, var(--bg-secondary) 0%, var(--bg-tertiary) 100%);
  border-radius: 10px;
}

.model-item.allocated .model-item-icon {
  background: var(--accent-bg);
}

.model-item-icon :deep(.model-logo-svg) {
  width: 28px;
  height: 28px;
}

.model-item-info {
  flex: 1;
  min-width: 0;
}

.model-item-name {
  font-weight: 600;
  color: var(--text-primary);
  font-size: 14px;
  margin-bottom: 6px;
}

.model-item-meta {
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
}

.model-item-meta .tag {
  font-size: 11px;
  padding: 3px 8px;
  border-radius: 999px;
  background: var(--bg-primary);
  color: var(--text-secondary);
  border: 1px solid var(--border-color);
}

.model-item-meta .tag-id {
  opacity: 0.7;
}

.model-item-check {
  width: 24px;
  height: 24px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.check-icon {
  width: 20px;
  height: 20px;
  background: var(--accent-color);
  color: white;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
  font-weight: bold;
}
</style>
