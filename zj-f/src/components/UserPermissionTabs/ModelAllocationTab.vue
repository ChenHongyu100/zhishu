<template>
  <div class="model-allocation-tab">
    <div v-if="isSuperAdmin" class="super-admin-notice">
      <svg viewBox="0 0 24 24" fill="none">
        <path d="M13 16h-1v-4h-1m1-4h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
      </svg>
      <p>超级管理员拥有所有可见模型的访问权限，无需单独分配</p>
    </div>

    <div v-else>
      <!-- 分配操作栏 -->
      <div class="allocation-actions">
        <div class="selected-info">
          <span class="selected-count">已分配 {{ selectedVisibleCount }} / {{ visibleModels.length }} 个可用模型</span>
          <span v-if="hiddenModels.length > 0" class="hidden-count">（{{ hiddenModels.length }} 个模型不可用）</span>
        </div>
        <div class="action-buttons">
          <button @click="selectAllVisible" class="action-btn" :disabled="isSaving || visibleModels.length === 0 || isAllSelected">
            <svg viewBox="0 0 24 24" fill="none" width="16" height="16">
              <path d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
            全部分配
          </button>
          <button @click="clearSelection" class="action-btn" :disabled="isSaving || selectedModelIds.length === 0">
            <svg viewBox="0 0 24 24" fill="none" width="16" height="16">
              <path d="M6 18L18 6M6 6l12 12" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
            全部取消
          </button>
          <button @click="$emit('save')" class="action-btn primary" :disabled="isSaving">
            <svg viewBox="0 0 24 24" fill="none" width="16" height="16">
              <path d="M5 13l4 4L19 7" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
            {{ isSaving ? '保存中...' : '保存更改' }}
          </button>
        </div>
      </div>

      <div class="models-list">
        <div class="model-items">
          <div
            v-for="model in availableModels"
            :key="model.id"
            class="model-item"
            :class="{ 
              'is-hidden': !model.is_visible, 
              'is-selected': isModelSelected(model.id),
              'is-disabled': !model.is_visible
            }"
          >
            <label class="model-checkbox" :class="{ 'is-disabled': !model.is_visible }">
              <input
                type="checkbox"
                :value="model.id"
                v-model="localSelectedIds"
                :disabled="!model.is_visible"
              />
              <div class="model-checkbox-visual"></div>
            </label>
            <div class="model-icon">
              <ModelLogo :icon="model.icon" :model-id="model.id" />
            </div>
            <div class="model-details">
              <div class="model-name">{{ model.name }}</div>
              <div class="model-provider">{{ getProviderLabel(model.provider) }}</div>
            </div>
            <div class="model-status">
              <span 
                v-if="!model.is_visible" 
                class="status-badge unavailable"
                title="此模型已被管理员隐藏，无法分配给用户"
              >
                <svg viewBox="0 0 24 24" fill="none" width="14" height="14">
                  <path d="M18.364 18.364A9 9 0 005.636 5.636m12.728 12.728A9 9 0 015.636 5.636m12.728 12.728L5.636 5.636" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                </svg>
                不可用
              </span>
              <span 
                v-else-if="isModelSelected(model.id)" 
                class="status-badge allocated"
                title="此模型已分配给该用户"
              >
                <svg viewBox="0 0 24 24" fill="none" width="14" height="14">
                  <path d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                </svg>
                已分配
              </span>
              <span 
                v-else 
                class="status-badge unallocated"
                title="此模型可用但未分配给该用户"
              >
                <svg viewBox="0 0 24 24" fill="none" width="14" height="14">
                  <circle cx="12" cy="12" r="9" stroke="currentColor" stroke-width="2"/>
                </svg>
                未分配
              </span>
            </div>
          </div>
        </div>

        <div v-if="availableModels.length === 0" class="empty-models">
          <svg viewBox="0 0 24 24" fill="none">
            <path d="M9.172 16.172a4 4 0 015.656 0M9 10h.01M15 10h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
          <p>暂无可用模型</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, nextTick } from 'vue'
import ModelLogo from '../ModelLogo.vue'

const props = defineProps({
  user: Object,
  availableModels: Array,
  selectedModelIds: Array,
  isSaving: Boolean
})

const emit = defineEmits(['save', 'update:selectedModelIds'])

const selectAllCheckbox = ref(null)

// 计算可见模型
const visibleModels = computed(() => {
  return props.availableModels.filter(m => m.is_visible)
})

// 计算隐藏的模型
const hiddenModels = computed(() => {
  return props.availableModels.filter(m => !m.is_visible)
})

// 计算选中的可见模型数量
const selectedVisibleCount = computed(() => {
  const selectedIdSet = new Set(props.selectedModelIds.map(String))
  return visibleModels.value.filter(m => selectedIdSet.has(String(m.id))).length
})

// 判断是否所有可见模型都被选中
const isAllSelected = computed(() => {
  if (visibleModels.value.length === 0) return false
  const selectedIdSet = new Set(props.selectedModelIds.map(String))
  return visibleModels.value.every(m => selectedIdSet.has(String(m.id)))
})

// 判断是否部分选中（用于 indeterminate 状态）
const isPartiallySelected = computed(() => {
  const selectedCount = selectedVisibleCount.value
  return selectedCount > 0 && selectedCount < visibleModels.value.length
})

// 更新全选复选框的 indeterminate 状态
watch(isPartiallySelected, (val) => {
  nextTick(() => {
    if (selectAllCheckbox.value) {
      selectAllCheckbox.value.indeterminate = val
    }
  })
})

// 本地选中的模型 ID（双向绑定）
const localSelectedIds = computed({
  get() {
    return props.selectedModelIds
  },
  set(value) {
    emit('update:selectedModelIds', value)
  }
})

const isSuperAdmin = computed(() => {
  return props.user?.is_superuser || false
})

// 判断模型是否被选中
const isModelSelected = (modelId) => {
  return props.selectedModelIds.map(String).includes(String(modelId))
}

// 处理全选/取消全选
const handleToggleAll = () => {
  if (isAllSelected.value) {
    // 取消全选
    clearSelection()
  } else {
    // 全选可见模型
    selectAllVisible()
  }
}

// 全选所有可见模型
const selectAllVisible = () => {
  const visibleIds = visibleModels.value.map(m => m.id)
  const currentSelected = [...props.selectedModelIds]

  // 合并当前选中和可见模型ID，去重
  const newSelection = [...new Set([...currentSelected, ...visibleIds])]
  emit('update:selectedModelIds', newSelection)
}

// 清空选择
const clearSelection = () => {
  emit('update:selectedModelIds', [])
}

const getProviderLabel = (provider) => {
  const labels = {
    'custom': '自定义',
    'openai': 'OpenAI',
    'zhipu': '智谱AI',
    'deepseek': 'DeepSeek',
    'moonshot': 'Moonshot',
    'xfyun': '讯飞星火',
    'openrouter': 'OpenRouter'
  }
  return labels[provider] || provider
}
</script>

<style scoped>
.model-allocation-tab {
  display: flex;
  flex-direction: column;
  height: 100%;
}

.super-admin-notice {
  margin: 32px 0;
  padding: 20px;
  background: rgba(255, 215, 0, 0.1);
  border: 1px solid rgba(255, 215, 0, 0.3);
  border-radius: 12px;
  display: flex;
  align-items: center;
  gap: 12px;
  color: var(--text-primary);
}

.super-admin-notice svg {
  width: 24px;
  height: 24px;
  flex-shrink: 0;
}

.super-admin-notice p {
  margin: 0;
  font-size: 14px;
}

.allocation-actions {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 20px;
  padding: 16px 20px;
  background: var(--bg-secondary);
  border-radius: 12px;
  border: 1px solid var(--border-color);
}

.selected-info {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.selected-count {
  font-size: 14px;
  font-weight: 500;
  color: var(--text-primary);
}

.hidden-count {
  font-size: 12px;
  color: var(--text-tertiary);
}

.action-buttons {
  display: flex;
  gap: 10px;
}

.action-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 9px 16px;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  background: var(--bg-primary);
  color: var(--text-primary);
  font-size: 13px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
}

.action-btn svg {
  flex-shrink: 0;
}

.action-btn:hover:not(:disabled) {
  background: var(--hover-bg);
  border-color: var(--accent-color);
  transform: translateY(-1px);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.action-btn.primary {
  background: var(--accent-color);
  color: white;
  border-color: var(--accent-color);
}

.action-btn.primary:hover:not(:disabled) {
  background: var(--accent-hover);
  box-shadow: 0 2px 12px rgba(var(--accent-rgb), 0.3);
}

.action-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.models-list {
  flex: 1;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
}

.model-items {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.model-item {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 16px 18px;
  background: var(--bg-primary);
  border: 1px solid var(--border-color);
  border-radius: 10px;
  transition: all 0.2s;
}

.model-item:hover:not(.is-disabled) {
  background: var(--hover-bg);
  border-color: var(--accent-color);
  transform: translateX(2px);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.model-item.is-selected {
  background: rgba(var(--accent-rgb), 0.06);
  border-color: rgba(var(--accent-rgb), 0.3);
}

.model-item.is-disabled {
  opacity: 0.5;
  background: var(--bg-secondary);
  cursor: not-allowed;
}

.model-item.is-hidden {
  background: repeating-linear-gradient(
    45deg,
    var(--bg-secondary),
    var(--bg-secondary) 10px,
    var(--bg-tertiary) 10px,
    var(--bg-tertiary) 20px
  );
}

.model-checkbox {
  position: relative;
  cursor: pointer;
}

.model-checkbox.is-disabled {
  cursor: not-allowed;
  opacity: 0.6;
}

.model-checkbox input[type="checkbox"] {
  position: absolute;
  opacity: 0;
  width: 0;
  height: 0;
}

.model-checkbox-visual {
  width: 18px;
  height: 18px;
  border: 2px solid var(--border-color);
  border-radius: 4px;
  background: var(--bg-primary);
  transition: all 0.2s;
  position: relative;
}

.model-checkbox input[type="checkbox"]:checked + .model-checkbox-visual {
  background: var(--accent-color);
  border-color: var(--accent-color);
}

.model-checkbox input[type="checkbox"]:checked + .model-checkbox-visual::after {
  content: '';
  position: absolute;
  left: 4px;
  top: 1px;
  width: 4px;
  height: 9px;
  border: solid white;
  border-width: 0 2px 2px 0;
  transform: rotate(45deg);
}

.model-checkbox input[type="checkbox"]:disabled + .model-checkbox-visual {
  opacity: 0.4;
  cursor: not-allowed;
}

.model-icon {
  width: 36px;
  height: 36px;
  background: var(--accent-bg);
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.model-details {
  flex: 1;
  min-width: 0;
}

.model-name {
  font-size: 14px;
  font-weight: 500;
  color: var(--text-primary);
  margin-bottom: 4px;
}

.model-provider {
  font-size: 12px;
  color: var(--text-secondary);
}

.model-status {
  flex-shrink: 0;
}

.status-badge {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-size: 12px;
  padding: 5px 12px;
  border-radius: 6px;
  font-weight: 500;
  transition: all 0.2s;
}

.status-badge svg {
  flex-shrink: 0;
}

/* 未分配 - 灰色 */
.status-badge.unallocated {
  background: var(--bg-secondary);
  color: var(--text-secondary);
  border: 1px solid var(--border-color);
}

/* 已分配 - 绿色 */
.status-badge.allocated {
  background: linear-gradient(135deg, rgba(16, 185, 129, 0.12), rgba(5, 150, 105, 0.12));
  color: #059669;
  border: 1px solid rgba(16, 185, 129, 0.3);
  font-weight: 600;
  box-shadow: 0 1px 3px rgba(16, 185, 129, 0.1);
}

/* 不可用 - 红色 */
.status-badge.unavailable {
  background: linear-gradient(135deg, rgba(239, 68, 68, 0.1), rgba(220, 38, 38, 0.1));
  color: #dc2626;
  border: 1px solid rgba(239, 68, 68, 0.25);
  font-weight: 500;
}

.empty-models {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px 20px;
  color: var(--text-tertiary);
  background: var(--bg-primary);
  border: 1px solid var(--border-color);
  border-radius: 10px;
}

.empty-models svg {
  width: 64px;
  height: 64px;
  margin-bottom: 16px;
}

.empty-models p {
  font-size: 14px;
  margin: 0;
}
</style>
