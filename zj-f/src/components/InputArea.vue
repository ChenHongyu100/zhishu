<template>
  <div :class="['input-wrapper', { centered: centered }]">
    <!-- 文件信息 -->
    <div class="file-info" v-if="selectedFile">
      <div class="file-details">
        <svg class="file-icon" viewBox="0 0 24 24" fill="none">
          <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8l-6-6z" stroke="currentColor" stroke-width="2"/>
          <path d="M14 2v6h6" stroke="currentColor" stroke-width="2"/>
        </svg>
        <span class="file-name">{{ selectedFile.name }}</span>
      </div>
      <button @click="$emit('remove-file')" class="remove-btn">
        <svg viewBox="0 0 24 24" fill="none">
          <path d="M18 6L6 18M6 6l12 12" stroke="currentColor" stroke-width="2"/>
        </svg>
      </button>
    </div>

    <!-- 输入框 -->
    <div class="input-box">
      <!-- 输入区域 -->
      <div class="input-main">
        <textarea 
          :value="modelValue" 
          @input="$emit('update:modelValue', $event.target.value)"
          @keydown.enter.exact.prevent="$emit('send')"
          @keydown.ctrl.enter="$emit('update:modelValue', modelValue + '\n')"
          :placeholder="t('chat.inputPlaceholder')"
          class="input-textarea"
          rows="1"
          ref="textarea"
        ></textarea>
      </div>

      <!-- 底部工具栏 -->
	      <div class="input-toolbar">
	        <div class="toolbar-left">
	          <label class="attach-btn" :title="t('chat.uploadDoc')">
	            <input type="file" accept=".docx" @change="$emit('file-select', $event)" hidden />
            <svg viewBox="0 0 24 24" fill="none">
              <path d="M21.44 11.05l-9.19 9.19a6 6 0 01-8.49-8.49l9.19-9.19a4 4 0 015.66 5.66l-9.2 9.19a2 2 0 01-2.83-2.83l8.49-8.48" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </label>

          <!-- 模型选择器 -->
		          <div class="model-selector-inline" v-click-outside="closeModelMenu">
		            <button 
		              ref="modelButtonEl"
		              @click.stop="availableModels.length > 0 ? toggleModelMenu() : null" 
		              class="model-btn-inline" 
		              :class="{ disabled: availableModels.length === 0 }"
		              :title="displayModel ? displayModel.name : (availableModels.length === 0 ? t('chat.noModelsAvailable') : t('chat.switchModel'))"
		            >
              <svg viewBox="0 0 24 24" fill="none" class="model-icon-svg">
                <path d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" stroke="currentColor" stroke-width="2"/>
              </svg>
	              <span class="model-text">{{ displayModel ? displayModel.name : (availableModels.length === 0 ? t('chat.noModel') : t('chat.selectModel')) }}</span>
	            </button>
            
	            <!-- 模型下拉菜单 -->
	            <transition name="dropdown">
	              <div
	                v-if="showModelMenu"
	                ref="modelDropdownEl"
	                class="model-dropdown"
	                :style="modelDropdownStyle"
	                @click.stop
	              >
		                <div class="model-dropdown-header">
		                  <span class="dropdown-title">{{ t('chat.selectModel') }}</span>
		                </div>
	                <div class="model-dropdown-list">
                  <button
                    v-for="model in sortedModels"
                    :key="model.id"
                    type="button"
                    class="model-dropdown-item"
                    :class="{ active: displayModel && model.id === displayModel.id }"
                    @click.stop="selectModel(model)"
                  >
                    <div class="model-dropdown-info">
                      <div class="model-dropdown-name">{{ model.name }}</div>
                      <div class="model-dropdown-desc">{{ model.description }}</div>
                    </div>
                    <svg v-if="currentModel && model.id === currentModel.id" viewBox="0 0 24 24" fill="none" class="model-check-icon">
                      <path d="M20 6L9 17l-5-5" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                    </svg>
                  </button>
                </div>
              </div>
            </transition>
          </div>

          <!-- 深度思考开关 -->
	          <button 
	            @click="toggleDeepThink" 
	            class="deep-think-btn"
	            :class="{ active: deepThinkEnabled }"
	            :title="deepThinkEnabled ? t('chat.deepThinkOn') : t('chat.deepThinkOff')"
	          >
            <svg viewBox="0 0 24 24" fill="none" class="deep-think-icon">
              <path d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            </svg>
	            <span>{{ t('chat.deepThink') }}</span>
	          </button>

          <!-- 知识库问答 -->
          <div class="kb-qa-wrapper" v-click-outside="closeKbPanel">
            <button
              type="button"
              class="kb-qa-btn"
              :class="{ active: kbEnabledUi }"
              :title="kbButtonTip"
              @click.stop="toggleKbPanel"
            >
              <svg viewBox="0 0 24 24" fill="none" class="kb-qa-icon">
                <path d="M4 19.5A2.5 2.5 0 016.5 17H20" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                <path d="M6.5 3H20v16H6.5A2.5 2.5 0 014 16.5v-11A2.5 2.5 0 016.5 3z" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/>
                <path d="M8 7h8M8 11h8" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
              </svg>
	              <div class="kb-qa-text">
	                <span class="kb-qa-label">{{ t('kb.label') }}</span>
	              </div>
	            </button>

            <transition name="dropdown">
              <div v-if="showKbPanel" class="kb-qa-panel" @click.stop>
	                <div class="kb-qa-panel-header">
	                  <div class="kb-qa-title">{{ t('kb.title') }}</div>
	                  <button class="kb-qa-close" type="button" @click="showKbPanel = false">{{ t('common.close') }}</button>
	                </div>

                <div class="kb-qa-row">
	                  <label class="kb-qa-switch">
	                    <input type="checkbox" v-model="kbEnabledUi" @change="emitKbSettings" />
	                    <span>{{ t('common.enable') }}</span>
	                  </label>
	                  <div class="kb-qa-hint">
	                    {{ t('kb.selectedCount', { count: kbSelectedIdsUi.length }) }}
	                  </div>
	                </div>

	                <div v-if="knowledgeBases.length === 0" class="kb-qa-empty-hint">
	                  {{ t('kb.emptyHint') }}
	                </div>

                <div v-else class="kb-select-list">
                  <label v-for="kb in knowledgeBases" :key="kb.id" class="kb-select-item">
                    <input type="checkbox" :value="String(kb.id)" v-model="kbSelectedIdsUi" :disabled="!kbEnabledUi" />
	                      <div class="kb-select-meta">
	                      <div class="kb-select-name">{{ kb.name }}</div>
	                      <div class="kb-select-desc">{{ kb.description || t('common.noDescription') }}</div>
	                    </div>
	                  </label>
	                </div>

	                <div class="kb-qa-grid">
	                  <label class="kb-qa-field">
	                    <span>{{ t('kb.topK') }}</span>
	                    <select v-model.number="kbTopKUi" @change="emitKbSettings" :disabled="!kbEnabledUi">
	                      <option v-for="n in 10" :key="n" :value="n">{{ n }}</option>
	                    </select>
	                  </label>
	
	                  <label class="kb-qa-field">
	                    <span>{{ t('kb.maxChunks') }}</span>
	                    <select v-model.number="kbMaxChunksUi" @change="emitKbSettings" :disabled="!kbEnabledUi">
	                      <option v-for="n in 12" :key="n" :value="n">{{ n }}</option>
	                    </select>
	                  </label>
	                </div>

	                <label class="kb-qa-check">
	                  <input type="checkbox" v-model="kbUseHybridUi" @change="emitKbSettings" :disabled="!kbEnabledUi" />
	                  <span>{{ t('kb.hybrid') }}</span>
	                </label>
	              </div>
	            </transition>
	          </div>
        </div>

        <div class="toolbar-right">
          <!-- 终止按钮 - 仅在处理中显示 -->
	          <button 
	            v-if="isProcessing"
	            @click="$emit('stop')" 
	            class="stop-btn"
	            :title="t('chat.stopConversation')"
	          >
            <svg viewBox="0 0 24 24" fill="none">
              <rect x="6" y="6" width="12" height="12" rx="2" fill="currentColor"/>
            </svg>
          </button>
          <!-- 发送按钮 - 非处理中显示 -->
          <button 
            v-else
            @click="$emit('send')" 
            :disabled="(!modelValue.trim() && !selectedFile) || availableModels.length === 0" 
            class="send-btn"
            :class="{ active: modelValue.trim() || selectedFile }"
          >
            <svg viewBox="0 0 24 24" fill="none">
              <path d="M5 12h14m-7-7l7 7-7 7" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </button>
        </div>
      </div>
    </div>

    <!-- 快捷功能按钮 -->
	    <div class="quick-actions" v-if="selectedFile">
	      <button 
	        @click="$emit('process-document')" 
	        :disabled="isProcessing" 
	        class="action-btn"
	        :title="t('doc.process.action')"
	      >
        <svg viewBox="0 0 24 24" fill="none">
          <path d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" stroke="currentColor" stroke-width="2"/>
        </svg>
	        <span>{{ t('doc.process.action') }}</span>
	      </button>

	      <button 
	        @click="$emit('analyze-ai')" 
	        :disabled="isProcessing" 
	        class="action-btn"
	        :title="t('doc.analyze.action')"
	      >
        <svg viewBox="0 0 24 24" fill="none">
          <circle cx="12" cy="12" r="3" stroke="currentColor" stroke-width="2"/>
          <path d="M12 1v6m0 6v6M23 12h-6m-6 0H1" stroke="currentColor" stroke-width="2"/>
        </svg>
	        <span>{{ t('doc.analyze.action') }}</span>
	      </button>
	    </div>
  </div>
</template>

<script setup>
import { ref, watch, nextTick, computed, onMounted, onBeforeUnmount } from 'vue'
import { useLanguage } from '../composables/useLanguage'

const { t } = useLanguage()

const props = defineProps({
  modelValue: String,
  selectedFile: Object,
  isProcessing: Boolean,
  centered: {
    type: Boolean,
    default: false
  },
  currentModel: Object,
  availableModels: {
    type: Array,
    default: () => []
  },
  deepThink: {
    type: Boolean,
    default: false
  },
  kbQaEnabled: {
    type: Boolean,
    default: true
  },
  kbQaTopK: {
    type: Number,
    default: 5
  },
  kbQaMaxChunks: {
    type: Number,
    default: 8
  },
  kbQaUseHybrid: {
    type: Boolean,
    default: true
  },
  knowledgeBases: {
    type: Array,
    default: () => []
  },
  kbSelectedIds: {
    type: Array,
    default: () => []
  }
})

const emit = defineEmits([
  'update:modelValue',
  'send',
  'stop',
  'file-select',
  'remove-file',
  'process-document',
  'analyze-ai',
  'model-change',
  'deep-think-change',
  'kb-qa-settings-change',
  'kb-selection-change'
])

const textarea = ref(null)
const showModelMenu = ref(false)
const currentModelUi = ref(props.currentModel ?? null)
const displayModel = computed(() => currentModelUi.value ?? props.currentModel ?? null)
const modelButtonEl = ref(null)
const modelDropdownEl = ref(null)
const modelDropdownStyle = ref({})

const sortedModels = computed(() => {
  const list = Array.isArray(props.availableModels) ? props.availableModels : []
  return [...list]
    .sort((a, b) => {
      const aOrder = Number.isFinite(a?.sort_order) ? a.sort_order : 0
      const bOrder = Number.isFinite(b?.sort_order) ? b.sort_order : 0
      if (aOrder !== bOrder) return aOrder - bOrder
      return String(a?.name || '').localeCompare(String(b?.name || ''), 'zh-Hans-CN')
    })
})

const positionModelDropdown = () => {
  if (!showModelMenu.value) return
  const trigger = modelButtonEl.value
  const dropdown = modelDropdownEl.value
  if (!trigger || !dropdown) return

  const padding = 12
  const gap = 4
  const vw = window.innerWidth || document.documentElement.clientWidth || 0
  const vh = window.innerHeight || document.documentElement.clientHeight || 0

  const triggerRect = trigger.getBoundingClientRect()
  const dropdownWidth = 320 // 固定菜单宽度

  // 计算可用高度（留出顶部和底部的 padding）
  const maxHeight = vh - padding * 2

  // 判断应该在左侧还是右侧展开
  const spaceOnLeft = triggerRect.left - padding
  const spaceOnRight = vw - triggerRect.right - padding
  const showOnLeft = spaceOnLeft >= dropdownWidth || spaceOnLeft > spaceOnRight

  // 计算水平位置
  let left
  if (showOnLeft) {
    // 在左侧展开，紧贴按钮
    left = triggerRect.left - dropdownWidth - gap
    if (left < padding) left = padding
  } else {
    // 在右侧展开，紧贴按钮
    left = triggerRect.right + gap
    // 确保不超出右边界
    if (left + dropdownWidth > vw - padding) {
      left = Math.max(padding, vw - padding - dropdownWidth)
    }
  }

  // 计算垂直位置：对齐按钮顶部（避免使用 maxHeight 导致始终吸顶）
  const dropdownHeight = Math.min(dropdown.scrollHeight || 0, maxHeight)
  let top = triggerRect.top
  // 确保菜单底部不超出屏幕
  if (top + dropdownHeight > vh - padding) {
    top = vh - padding - dropdownHeight
  }
  if (top < padding) top = padding

  modelDropdownStyle.value = {
    position: 'fixed',
    top: `${top}px`,
    left: `${left}px`,
    width: `${dropdownWidth}px`,
    maxHeight: `${maxHeight}px`
  }
}
const deepThinkEnabled = ref(props.deepThink)
const showKbPanel = ref(false)
const kbEnabledUi = ref(props.kbQaEnabled)
const kbTopKUi = ref(props.kbQaTopK)
const kbMaxChunksUi = ref(props.kbQaMaxChunks)
const kbUseHybridUi = ref(props.kbQaUseHybrid)
const kbSelectedIdsUi = ref((props.kbSelectedIds || []).map((id) => String(id)))
const kbButtonTip = computed(() => {
  return kbEnabledUi.value ? t('kb.tipOn') : t('kb.tipOff')
})

// 监听 props.deepThink 变化
watch(() => props.deepThink, (newVal) => {
  deepThinkEnabled.value = newVal
})

watch(
  () => [props.kbQaEnabled, props.kbQaTopK, props.kbQaMaxChunks, props.kbQaUseHybrid],
  ([enabled, topK, maxChunks, useHybrid]) => {
    kbEnabledUi.value = enabled
    kbTopKUi.value = topK
    kbMaxChunksUi.value = maxChunks
    kbUseHybridUi.value = useHybrid
  }
)

watch(
  () => props.kbSelectedIds,
  (ids) => {
    kbSelectedIdsUi.value = Array.isArray(ids) ? ids.map((id) => String(id)) : []
  },
  { deep: true }
)

watch(
  kbSelectedIdsUi,
  (ids) => {
    const normalized = Array.isArray(ids) ? ids.map((id) => String(id)) : []
    emit('kb-selection-change', [...new Set(normalized)])
  },
  { deep: true }
)

// 切换深度思考
const toggleDeepThink = () => {
  deepThinkEnabled.value = !deepThinkEnabled.value
  emit('deep-think-change', deepThinkEnabled.value)
}

// 切换模型菜单
const toggleModelMenu = () => {
  showModelMenu.value = !showModelMenu.value
  if (showModelMenu.value) {
    nextTick(() => positionModelDropdown())
  }
}

// 关闭模型菜单
const closeModelMenu = () => {
  showModelMenu.value = false
}

// 选择模型
const selectModel = async (model) => {
  showModelMenu.value = false
  currentModelUi.value = model
  await nextTick()
  emit('model-change', model)
}

watch(
  () => props.currentModel?.id,
  () => {
    showModelMenu.value = false
    currentModelUi.value = props.currentModel ?? null
  }
)

watch(showModelMenu, (open) => {
  if (!open) return
  nextTick(() => positionModelDropdown())
})

onMounted(() => {
  window.addEventListener('resize', positionModelDropdown)
  window.addEventListener('scroll', positionModelDropdown, true)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', positionModelDropdown)
  window.removeEventListener('scroll', positionModelDropdown, true)
})

const toggleKbPanel = () => {
  showKbPanel.value = !showKbPanel.value
}

const closeKbPanel = () => {
  showKbPanel.value = false
}

const emitKbSettings = () => {
  emit('kb-qa-settings-change', {
    enabled: kbEnabledUi.value,
    ragTopK: Math.max(1, Math.min(Number(kbTopKUi.value) || 5, 20)),
    ragMaxChunks: Math.max(1, Math.min(Number(kbMaxChunksUi.value) || 8, 20)),
    useHybrid: kbUseHybridUi.value
  })
}

// 点击外部关闭菜单的指令
const vClickOutside = {
  mounted(el, binding) {
    el.__clickOutsideHandler__ = (event) => {
      if (!(el === event.target || el.contains(event.target))) binding.value()
    }
    document.addEventListener('pointerdown', el.__clickOutsideHandler__)
  },
  unmounted(el) {
    if (!el.__clickOutsideHandler__) return
    document.removeEventListener('pointerdown', el.__clickOutsideHandler__)
    delete el.__clickOutsideHandler__
  }
}

// 自动调整输入框高度
watch(() => props.modelValue, () => {
  nextTick(() => {
    if (textarea.value) {
      textarea.value.style.height = 'auto'
      textarea.value.style.height = Math.min(textarea.value.scrollHeight, 120) + 'px'
    }
  })
})
</script>

<style scoped>
.input-wrapper {
  padding: 10px 70px 30px;
  display: flex;
  flex-direction: column;
  gap: 12px;
  flex-shrink: 0;
}

.input-wrapper.centered {
  width: 100%;
  padding: 0;
}

.input-box {
  max-width: 900px;
  margin: 0 auto;
  width: 100%;
  background: var(--bg-primary);
  border: 1px solid var(--border-color);
  border-radius: 16px;
  padding: 16px 20px;
  transition: all 0.3s;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.centered .input-box {
  padding: 20px 24px;
}

.input-box:focus-within {
  border-color: var(--accent-color);
  box-shadow: 0 0 0 3px var(--focus-ring);
}

.input-main {
  width: 100%;
  min-height: 60px;
}

.input-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding-top: 8px;
  border-top: 1px solid var(--border-color);
}

.toolbar-left {
  display: flex;
  align-items: center;
  gap: 8px;
}

.toolbar-right {
  display: flex;
  align-items: center;
  gap: 8px;
}

.attach-btn {
  width: 32px;
  height: 32px;
  border: none;
  background: transparent;
  color: var(--text-tertiary);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
  flex-shrink: 0;
  border-radius: 6px;
}

.attach-btn:hover {
  background: var(--hover-bg);
  color: var(--accent-color);
}

.attach-btn svg {
  width: 20px;
  height: 20px;
}

.model-selector-inline {
  position: relative;
  flex-shrink: 0;
}

.model-btn-inline {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  background: transparent;
  border: 1px solid var(--border-color);
  border-radius: 16px;
  cursor: pointer;
  transition: all 0.2s;
  font-size: 13px;
  color: var(--text-secondary);
  font-family: inherit;
  white-space: nowrap;
}

.model-btn-inline:hover {
  border-color: var(--accent-color);
  color: var(--accent-color);
  background: var(--accent-bg);
}

.model-btn-inline.disabled {
  opacity: 0.5;
  cursor: not-allowed;
  background: var(--bg-tertiary);
  color: var(--text-tertiary);
}

.model-btn-inline.disabled:hover {
  border-color: var(--border-color);
  color: var(--text-tertiary);
  background: var(--bg-tertiary);
}

.model-icon-svg {
  width: 16px;
  height: 16px;
  flex-shrink: 0;
}

.model-text {
  font-weight: 600;
}

/* 模型下拉菜单 */
.model-dropdown {
  position: fixed;
  background: var(--bg-primary);
  border-radius: 12px;
  box-shadow: 0 8px 24px var(--shadow), 0 0 0 1px var(--border-color);
  width: 320px;
  overflow: hidden;
  z-index: 1000;
}

.model-dropdown-header {
  padding: 12px 16px;
  border-bottom: 1px solid var(--border-color);
  background: var(--bg-tertiary);
}

.dropdown-title {
  font-size: 13px;
  font-weight: 600;
  color: var(--text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.5px;
}

.model-dropdown-list {
  max-height: 400px;
  overflow-y: auto;
}

.provider-group {
  border-bottom: 1px solid var(--border-color);
}

.provider-group:last-child {
  border-bottom: none;
}

.provider-group-header {
  width: 100%;
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px 16px;
  cursor: pointer;
  transition: all 0.2s;
  background: none;
  border: none;
  text-align: left;
  color: inherit;
}

.provider-group-header:hover {
  background: var(--hover-bg);
}

.provider-group-info {
  flex: 1;
  min-width: 0;
}

.provider-group-name {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
}

.provider-chevron {
  width: 18px;
  height: 18px;
  color: var(--text-tertiary);
  transition: transform 0.2s ease;
  flex-shrink: 0;
}

.provider-group-header.expanded .provider-chevron {
  transform: rotate(90deg);
}

.provider-group-items {
  padding-bottom: 8px;
}

.model-dropdown-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px 16px 10px 24px;
  cursor: pointer;
  transition: all 0.2s;
  border-bottom: 1px solid var(--border-color);
  background: none;
  border-left: none;
  border-right: none;
  border-top: none;
  width: 100%;
  text-align: left;
}

.model-dropdown-item:last-child {
  border-bottom: none;
}

.model-dropdown-item:hover {
  background: var(--hover-bg);
}

.model-dropdown-item.active {
  background: var(--accent-bg);
}

.model-dropdown-info {
  flex: 1;
  min-width: 0;
}

.model-dropdown-name {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 2px;
}

.model-dropdown-item.active .model-dropdown-name {
  color: var(--accent-color);
}

.model-dropdown-desc {
  font-size: 12px;
  color: var(--text-tertiary);
  line-height: 1.4;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.model-check-icon {
  width: 20px;
  height: 20px;
  color: var(--accent-color);
  flex-shrink: 0;
}

/* 下拉动画 - 从左侧滑出 */
.dropdown-enter-active {
  animation: dropdownIn 0.2s cubic-bezier(0.16, 1, 0.3, 1);
}

.dropdown-leave-active {
  animation: dropdownOut 0.15s cubic-bezier(0.7, 0, 0.84, 0);
}

@keyframes dropdownIn {
  from {
    opacity: 0;
    transform: translateX(-12px) scale(0.96);
  }
  to {
    opacity: 1;
    transform: translateX(0) scale(1);
  }
}

@keyframes dropdownOut {
  from {
    opacity: 1;
    transform: translateX(0) scale(1);
  }
  to {
    opacity: 0;
    transform: translateX(-12px) scale(0.96);
  }
}

.input-textarea {
  width: 100%;
  border: none;
  outline: none;
  background: transparent;
  resize: none;
  font-size: 14px;
  line-height: 1.6;
  font-family: inherit;
  color: var(--text-primary);
  min-height: 60px;
  max-height: 200px;
  padding: 0;
}

.input-textarea::placeholder {
  color: var(--text-tertiary);
}

.send-btn {
  width: 32px;
  height: 32px;
  border: none;
  background: var(--bg-secondary);
  color: var(--text-tertiary);
  border-radius: 50%;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
  flex-shrink: 0;
}

.send-btn.active {
  background: var(--accent-color);
  color: white;
}

.stop-btn {
  width: 32px;
  height: 32px;
  border: none;
  background: var(--danger-color);
  color: white;
  border-radius: 50%;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
  flex-shrink: 0;
  animation: pulse 1.5s infinite;
}

.stop-btn:hover {
  background: var(--danger-hover);
  transform: scale(1.05);
}

.stop-btn svg {
  width: 14px;
  height: 14px;
}

@keyframes pulse {
  0%, 100% {
    box-shadow: 0 0 0 0 rgba(244, 67, 54, 0.4);
  }
  50% {
    box-shadow: 0 0 0 8px rgba(244, 67, 54, 0);
  }
}

/* 深度思考按钮 */
.deep-think-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  background: transparent;
  border: 1px solid var(--border-color);
  border-radius: 16px;
  cursor: pointer;
  transition: all 0.2s;
  font-size: 13px;
  color: var(--text-secondary);
  font-family: inherit;
  white-space: nowrap;
}

.deep-think-btn span {
  font-weight: 600;
}

.deep-think-btn:hover,
.deep-think-btn.active,
.deep-think-btn.active:hover {
  border-color: var(--accent-color);
  color: var(--accent-color);
  background: var(--accent-bg);
}

.deep-think-icon {
  width: 16px;
  height: 16px;
  flex-shrink: 0;
}

.kb-qa-wrapper {
  position: relative;
  flex-shrink: 0;
}

.kb-qa-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 6px 12px;
  background: transparent;
  border: 1px solid var(--border-color);
  border-radius: 16px;
  cursor: pointer;
  transition: all 0.2s;
  font-size: 13px;
  color: var(--text-secondary);
  font-family: inherit;
  white-space: nowrap;
  text-align: left;
}

.kb-qa-btn:hover,
.kb-qa-btn.active,
.kb-qa-btn.active:hover {
  border-color: var(--accent-color);
  color: var(--accent-color);
  background: var(--accent-bg);
}

.kb-qa-icon {
  width: 16px;
  height: 16px;
  flex-shrink: 0;
}

.kb-qa-text {
  display: flex;
  align-items: center;
}

.kb-qa-label {
  font-weight: 600;
}

.kb-qa-panel {
  position: absolute;
  bottom: calc(100% + 8px);
  left: 0;
  width: 320px;
  background: var(--bg-primary);
  border-radius: 12px;
  box-shadow: 0 8px 24px var(--shadow), 0 0 0 1px var(--border-color);
  padding: 12px;
  z-index: 1000;
}

.kb-qa-panel-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding-bottom: 10px;
  border-bottom: 1px solid var(--border-color);
  margin-bottom: 10px;
}

.kb-qa-title {
  font-size: 13px;
  font-weight: 700;
  color: var(--text-primary);
}

.kb-qa-close {
  border: none;
  background: transparent;
  color: var(--text-tertiary);
  cursor: pointer;
  font-size: 12px;
}

.kb-qa-close:hover {
  color: var(--text-primary);
}

.kb-qa-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  margin-bottom: 10px;
}

.kb-qa-switch {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  color: var(--text-primary);
}

.kb-qa-switch input {
  width: 16px;
  height: 16px;
}

.kb-qa-hint {
  font-size: 12px;
  color: var(--text-tertiary);
}

.kb-qa-empty-hint {
  font-size: 12px;
  color: var(--text-tertiary);
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-radius: 10px;
  padding: 8px 10px;
  margin-bottom: 10px;
}

.kb-select-list {
  margin-bottom: 10px;
  border: 1px solid var(--border-color);
  border-radius: 10px;
  overflow: hidden;
  max-height: 220px;
  overflow-y: auto;
  background: var(--bg-primary);
}

.kb-select-item {
  display: flex;
  gap: 10px;
  align-items: flex-start;
  padding: 10px;
  border-bottom: 1px solid var(--border-color);
  cursor: pointer;
}

.kb-select-item:last-child {
  border-bottom: none;
}

.kb-select-item input[type="checkbox"] {
  margin-top: 3px;
}

.kb-select-meta {
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.kb-select-name {
  font-size: 13px;
  font-weight: 600;
  color: var(--text-primary);
}

.kb-select-desc {
  font-size: 12px;
  color: var(--text-tertiary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.kb-qa-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
  margin-bottom: 10px;
}

.kb-qa-field {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.kb-qa-field span {
  font-size: 12px;
  color: var(--text-secondary);
}

.kb-qa-field select {
  width: 100%;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  padding: 8px 10px;
  background: var(--bg-primary);
  color: var(--text-primary);
  font-size: 13px;
}

.kb-qa-field select:focus {
  outline: none;
  border-color: var(--accent-color);
  box-shadow: 0 0 0 3px var(--focus-ring);
}

.kb-qa-check {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 13px;
  color: var(--text-primary);
}

.kb-qa-check input {
  width: 16px;
  height: 16px;
}

.send-btn.active:hover:not(:disabled) {
  background: var(--accent-hover);
}

.send-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.send-btn svg {
  width: 18px;
  height: 18px;
}

.quick-actions {
  display: flex;
  gap: 12px;
  justify-content: center;
  flex-wrap: wrap;
  max-width: 900px;
  margin: 0 auto;
}

.action-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 20px;
  background: var(--bg-primary);
  border: 1px solid var(--border-color);
  border-radius: 20px;
  font-size: 14px;
  color: var(--text-secondary);
  cursor: pointer;
  transition: all 0.3s;
  font-family: inherit;
}

.action-btn:hover:not(:disabled) {
  border-color: var(--accent-color);
  color: var(--accent-color);
  background: var(--accent-bg);
  transform: translateY(-2px);
  box-shadow: 0 4px 12px var(--focus-ring);
}

.action-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.action-btn svg {
  width: 18px;
  height: 18px;
}

.file-info {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 16px;
  background: var(--accent-bg);
  border: 1px solid var(--focus-ring);
  border-radius: 12px;
  animation: slideIn 0.3s ease;
  max-width: 900px;
  margin: 0 auto;
}

@keyframes slideIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.file-details {
  display: flex;
  align-items: center;
  gap: 12px;
}

.file-icon {
  width: 24px;
  height: 24px;
  color: var(--accent-color);
}

.file-name {
  font-size: 14px;
  color: var(--text-primary);
  font-weight: 500;
}

.remove-btn {
  background: none;
  border: none;
  cursor: pointer;
  padding: 4px;
  color: #999;
  transition: color 0.2s;
}

.remove-btn:hover {
  color: #f44336;
}

.remove-btn svg {
  width: 20px;
  height: 20px;
}
</style>
