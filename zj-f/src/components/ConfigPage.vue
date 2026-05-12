<template>
  <div class="config-page">
    <div class="config-header">
      <div class="header-left">
        <button @click="handleBack" class="back-btn">
          <svg viewBox="0 0 24 24" fill="none">
            <path d="M15 18l-6-6 6-6" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
          </svg>
        </button>
        <div class="breadcrumb">
          <svg viewBox="0 0 24 24" fill="none" class="home-icon">
            <path d="M3 12l2-2m0 0l7-7 7 7M5 10v10a1 1 0 001 1h3m10-11l2 2m-2-2v10a1 1 0 01-1 1h-3m-6 0a1 1 0 001-1v-4a1 1 0 011-1h2a1 1 0 011 1v4a1 1 0 001 1m-6 0h6" stroke="currentColor" stroke-width="2"/>
          </svg>
          <span class="separator">›</span>
          <span>{{ currentTabTitle }}</span>
        </div>
      </div>
    </div>

    <div class="config-content">
	      <div class="config-sidebar">
	        <div class="sidebar-section">
	          <div class="sidebar-item" :class="{ active: currentTab === 'models' }" @click="currentTab = 'models'">
            <svg viewBox="0 0 24 24" fill="none">
              <path d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" stroke="currentColor" stroke-width="2"/>
            </svg>
	            <span>{{ t('模型与 API') }}</span>
	          </div>
	          <div class="sidebar-item" :class="{ active: currentTab === 'agents' }" @click="handleAgents">
            <svg viewBox="0 0 24 24" fill="none">
              <path d="M12 6.253v13m0-13C10.832 5.477 9.246 5 7.5 5S4.168 5.477 3 6.253v13C4.168 18.477 5.754 18 7.5 18s3.332.477 4.5 1.253m0-13C13.168 5.477 14.754 5 16.5 5c1.747 0 3.332.477 4.5 1.253v13C19.832 18.477 18.247 18 16.5 18c-1.746 0-3.332.477-4.5 1.253" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
	            <span>{{ t('智能体') }}</span>
	          </div>
	          <div class="sidebar-item" :class="{ active: currentTab === 'workbench' }" @click="currentTab = 'workbench'">
            <svg viewBox="0 0 24 24" fill="none">
              <path d="M4 6a2 2 0 012-2h12a2 2 0 012 2v12a2 2 0 01-2 2H6a2 2 0 01-2-2V6z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
              <path d="M10 2v4M14 2v4M6 10h12" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            </svg>
	            <span>{{ t('工作台') }}</span>
	          </div>
	          <div class="sidebar-item" :class="{ active: currentTab === 'workflow' }" @click="currentTab = 'workflow'">
            <svg viewBox="0 0 24 24" fill="none">
              <path d="M9 3v2m6-2v2M9 19v2m6-2v2M5 9H3m2 6H3m18-6h-2m2 6h-2M7 19h10a2 2 0 002-2V7a2 2 0 00-2-2H7a2 2 0 00-2 2v10a2 2 0 002 2zM9 9h6v6H9V9z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
	            <span>{{ t('工作流') }}</span>
	          </div>
	          <div class="sidebar-item" :class="{ active: currentTab === 'plugins' }" @click="currentTab = 'plugins'">
            <svg viewBox="0 0 24 24" fill="none">
              <path d="M14.7 6.3a1 1 0 010 1.4l-1.6 1.6a1 1 0 01-1.4 0l-3.77-3.77a6 6 0 01-7.94 7.94l-6.91 6.91a2.12 2.12 0 010 3l-2.3 2.3a2.12 2.12 0 01-3 0L2.11 19a2.12 2.12 0 010-3l2.3-2.3a2.12 2.12 0 013 0l6.91-6.91a6 6 0 017.94-7.94l3.76-3.76a1 1 0 011.4 0l1.6 1.6a1 1 0 010 1.4l-3.77 3.77a6 6 0 01-7.94 7.94l6.91 6.91a2.12 2.12 0 010 3l-2.3 2.3a2.12 2.12 0 01-3 0l-4.24-4.24a2.12 2.12 0 010-3l2.3-2.3a2.12 2.12 0 013 0l6.91-6.91a6 6 0 017.94-7.94l3.76-3.76z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" transform="translate(3, 2) scale(0.65)"/>
            </svg>
	            <span>{{ t('插件管理') }}</span>
	          </div>
	          <div class="sidebar-item" :class="{ active: currentTab === 'usage' }" @click="currentTab = 'usage'">
            <svg viewBox="0 0 24 24" fill="none">
              <path d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            </svg>
	            <span>{{ t('用量统计') }}</span>
	          </div>
	          <div v-if="isSuperAdmin" class="sidebar-item" :class="{ active: currentTab === 'permissions' }" @click="currentTab = 'permissions'">
            <svg viewBox="0 0 24 24" fill="none">
              <path d="M9 12l2 2 4-4m5.618-4.016A11.955 11.955 0 0112 2.944a11.955 11.955 0 01-8.618 3.04A12.02 12.02 0 003 9c0 5.591 3.824 10.29 9 11.622 5.176-1.332 9-6.03 9-11.622 0-1.042-.133-2.052-.382-3.016z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
	            <span>{{ t('用户权限') }}</span>
	          </div>
	        </div>
	      </div>

	      <div class="config-main">
	        <div v-show="currentTab === 'models'" class="models-page">
	          <!-- 厂商与 API 配置 -->
	          <section class="provider-section">
	            <div class="provider-header">
	              <div class="provider-title">
	                <h3>{{ t('厂商与 API 配置') }}</h3>
	                <p>{{ t('选择厂商后配置该厂商的模型，同时可选择已创建的 AI 配置。') }}</p>
	              </div>
	              <div class="provider-header-actions">
	                <button class="btn btn-ghost" type="button" :disabled="configsLoading" @click="refreshModelConfigs">
	                  {{ configsLoading ? t('刷新中…') : t('刷新') }}
	                </button>
	              </div>
	            </div>

            <div class="provider-segment" role="tablist" :aria-label="t('厂商选择')">
              <button
                v-for="p in PROVIDERS"
                :key="p.id"
                type="button"
                class="provider-chip"
                role="tab"
                :class="{ active: selectedProvider === p.id }"
                :aria-selected="selectedProvider === p.id"
                :title="p.desc"
                @click="selectProvider(p.id)"
              >
                <span class="provider-chip-icon">
                  <ModelLogo :icon="p.icon" :model-id="p.id" />
                </span>
                <span class="provider-chip-name">{{ p.name }}</span>
              </button>
            </div>

	            <div class="provider-panel">
	              <div class="provider-panel-left">
	                <div class="panel-title-row">
	                  <h4>{{ t('已创建 AI') }}</h4>
	                  <span class="panel-subtitle">{{ t('配置数量', { count: providerConfigs.length }) }} · {{ t('点击条目编辑') }}</span>
	                </div>
	
	                <div v-if="configsError" class="provider-error">{{ configsError }}</div>
	                <div v-else-if="configsLoading" class="provider-loading">{{ t('正在加载配置…') }}</div>
	                <div v-else-if="providerConfigs.length === 0" class="provider-empty">
	                  {{ t('暂无该厂商配置，右侧创建一个即可。') }}
	                </div>

	                <div v-else class="provider-config-list">
	                  <div
	                    v-for="cfg in providerConfigs"
	                    :key="cfg.id"
	                    class="provider-config-item"
	                    :class="{ active: !!cfg.is_active, selected: editingConfigId === cfg.id }"
	                    role="button"
	                    tabindex="0"
	                    :aria-label="t('点击编辑配置：{name}', { name: cfg.name })"
	                    @click="editProviderConfig(cfg)"
	                    @keydown.enter.prevent="editProviderConfig(cfg)"
	                    @keydown.space.prevent="editProviderConfig(cfg)"
	                  >
	                    <div class="provider-config-main">
	                      <div class="provider-config-top">
	                        <span class="status-dot" :class="{ on: !!cfg.is_active }" aria-hidden="true"></span>
	                        <span class="provider-config-title">{{ cfg.name }}</span>
	                        <span v-if="editingConfigId === cfg.id" class="badge badge-ghost">{{ t('编辑中') }}</span>
	                        <span v-if="cfg.is_active" class="badge">{{ t('启用') }}</span>
	                      </div>
	                      <div class="provider-config-sub">
	                        <span class="mono">#{{ cfg.id }}</span>
	                        <span class="dot">·</span>
	                        <span class="muted">{{ cfg.model_name }}</span>
	                      </div>
	                      <div class="provider-config-url" :title="cfg.api_url">{{ cfg.api_url }}</div>
                    </div>
	                      <div class="provider-config-actions" @click.stop>
	                        <div class="provider-config-toggle">
	                          <span class="provider-config-toggle-label">{{ cfg.is_active ? t('已启用') : t('应用') }}</span>
	                          <ToggleSwitch
	                            :model-value="!!cfg.is_active"
	                            :aria-label="t('切换启用状态')"
	                            @toggle="toggleProviderConfig(cfg)"
	                          />
	                        </div>
	                        <button type="button" class="icon-btn danger" :aria-label="t('删除')"
	                          @click.stop="deleteProviderConfig(cfg)"
	                        >
	                          <svg viewBox="0 0 24 24" fill="none" aria-hidden="true">
	                            <path d="M6 7h12m-1 0l-1 14H8L7 7m3-3h4l1 3H9l1-3z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
	                          </svg>
	                        </button>
	                      </div>
	                  </div>
	                </div>
	              </div>

	              <div class="provider-panel-right">
	                <div class="panel-title-row">
	                  <h4>{{ editingConfigId ? t('编辑配置') : t('创建配置') }}</h4>
	                  <span class="panel-subtitle">{{ currentProviderMeta?.name }}</span>
	                </div>

                <form class="provider-form" @submit.prevent="submitProviderConfig(activateAfterSubmit)">
	                  <div class="form-grid">
	                    <label class="form-field">
	                      <span>{{ t('名称') }}</span>
	                      <input v-model.trim="providerForm.name" type="text" :placeholder="t('例如：我的 DeepSeek 配置')" required />
	                    </label>
	                    <label class="form-field">
	                      <span>{{ t('模型标识') }}</span>
                      <input v-model.trim="providerForm.model_name" type="text" placeholder="例如：deepseek-chat / deepseek-ai/DeepSeek-R1 / glm-4" required />
                    </label>
                    <label class="form-field full">
                      <span>API 地址</span>
                      <input v-model.trim="providerForm.api_url" type="text" placeholder="https://…" required />
                    </label>
                    <label class="form-field full">
                      <span>API Key（仅写入，不回显）</span>
                      <input v-model.trim="providerForm.api_key" type="password" placeholder="留空表示不更新（编辑时）" :required="!editingConfigId" />
                    </label>
	                  </div>

	                  <details class="advanced">
	                    <summary>{{ t('高级参数') }}</summary>
	                    <div class="form-grid">
	                      <label class="form-field">
	                        <span>max_tokens</span>
	                        <input v-model.number="providerForm.max_tokens" type="number" min="1" max="200000" />
	                      </label>
	                      <label class="form-field">
	                        <span>temperature</span>
	                        <input v-model.number="providerForm.temperature" type="number" min="0" max="2" step="0.1" />
	                      </label>
	                      <label class="form-field">
	                        <span>top_p</span>
	                        <input v-model.number="providerForm.top_p" type="number" min="0" max="1" step="0.05" />
	                      </label>
	                      <label class="form-field">
	                        <span>presence_penalty</span>
	                        <input v-model.number="providerForm.presence_penalty" type="number" min="-2" max="2" step="0.1" />
	                      </label>
	                      <label class="form-field">
	                        <span>frequency_penalty</span>
	                        <input v-model.number="providerForm.frequency_penalty" type="number" min="-2" max="2" step="0.1" />
	                      </label>
	                    </div>
	                  </details>

                  <div class="form-actions">
                    <button v-if="editingConfigId" type="button" class="btn btn-ghost" @click="cancelEdit">取消</button>
                    <button type="button" class="btn btn-ghost" @click="fillProviderDefaults">填充默认</button>
                    <label class="inline-toggle">
                      <span>{{ editingConfigId ? t('保存后启用') : t('创建后启用') }}</span>
                      <ToggleSwitch :model-value="activateAfterSubmit" @toggle="activateAfterSubmit = !activateAfterSubmit" />
                    </label>
                    <button type="submit" class="btn btn-primary">{{ editingConfigId ? t('保存') : t('创建') }}</button>
                  </div>
                </form>
              </div>
            </div>
          </section>
        </div>

        <div v-show="currentTab === 'agents'" class="agents-settings">
          <div class="agents-panel">
            <KnowledgeBase
              :initial-kbs="props.knowledgeBases"
              @update-kbs="handleKnowledgeBasesUpdated"
            />
          </div>
        </div>

        <div v-show="currentTab === 'usage'" class="usage-settings">
          <UsageStatistics embedded />
        </div>

        <div v-show="currentTab === 'permissions'" class="permissions-settings">
          <UserPermissionManagement />
        </div>

        <div v-show="currentTab === 'workbench'" class="workbench-settings">
          <AgentWorkbench />
        </div>

        <div v-show="currentTab === 'workflow'" class="workflow-settings">
          <WorkflowEditor />
        </div>

        <div v-show="currentTab === 'plugins'" class="plugins-settings">
          <PluginManagement />
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, computed, reactive, useAttrs } from 'vue'
import axios from 'axios'
import { useLanguage } from '../composables/useLanguage'
import KnowledgeBase from './KnowledgeBase.vue'
import ToggleSwitch from './ToggleSwitch.vue'
import UserPermissionManagement from './UserPermissionManagement.vue'
import UsageStatistics from './UsageStatistics.vue'
import ModelLogo from './ModelLogo.vue'
import AgentWorkbench from './AgentWorkbench.vue'
import WorkflowEditor from './WorkflowEditor.vue'
import PluginManagement from './PluginManagement.vue'
import {
  loadConfiguredModelsFromStorage,
  saveConfiguredModelsToStorage,
  sortConfiguredModels
} from '../utils/models.js'
import { getUserInfo, getModelConfigs, createModelConfig, activateModelConfig, deactivateModelConfig, deleteModelConfig } from '../api/index.js'
import router from '../router'

const { t } = useLanguage()

const props = defineProps({
  knowledgeBases: {
    type: Array,
    default: () => []
  }
})

const emit = defineEmits(['close', 'models-updated', 'update-kbs'])
const attrs = useAttrs()

const handleBack = () => {
  if (attrs.onClose) {
    emit('close')
    return
  }
  router.back()
}

const handleKnowledgeBasesUpdated = (kbs) => {
  emit('update-kbs', kbs)
}

const currentTab = ref('models')
const configuredModels = ref(loadConfiguredModelsFromStorage())
const currentUser = ref(null)

const ALL_PROVIDERS = [
  {
    id: 'deepseek',
    name: 'DeepSeek',
    icon: 'deepseek',
    desc: 'DeepSeek 官方 / OpenAI 兼容接口'
  },
  {
    id: 'siliconflow',
    name: '硅基流动',
    icon: 'siliconflow',
    desc: 'SiliconFlow（OpenAI 兼容）'
  },
  {
    id: 'zhipu',
    name: '智谱AI',
    icon: 'zhipu',
    desc: 'BigModel / GLM 系列'
  },
  {
    id: 'moonshot',
    name: 'Moonshot AI',
    icon: 'moonshot',
    desc: 'Kimi 智能助手，长文本理解'
  },
  {
    id: 'xfyun',
    name: '讯飞星火',
    icon: 'xfyun',
    desc: '科大讯飞星火认知大模型'
  }
]

// 所有用户都可以看到所有厂商（允许用户自己配置API）
const PROVIDERS = ALL_PROVIDERS

const selectedProvider = ref('zhipu')
const configsLoading = ref(false)
const configsError = ref('')
const modelConfigs = ref([])
const editingConfigId = ref(null)
const activateAfterSubmit = ref(true)

const providerForm = reactive({
  name: '',
  provider: '',
  api_url: '',
  api_key: '',
  model_name: '',
  max_tokens: 2000,
  temperature: 0.7,
  top_p: 1.0,
  presence_penalty: 0.0,
  frequency_penalty: 0.0
})

const currentProviderMeta = computed(() => PROVIDERS.find(p => p.id === selectedProvider.value) || null)
const providerConfigs = computed(() => {
  const provider = selectedProvider.value
  return (modelConfigs.value || [])
    .filter(c => String(c?.provider).trim() === provider)
    .sort((a, b) => {
      if (!!a.is_active !== !!b.is_active) return a.is_active ? -1 : 1
      return String(b?.updated_at || '').localeCompare(String(a?.updated_at || ''))
    })
})

const isSuperAdmin = computed(() => {
  return currentUser.value?.is_superuser || false
})

const currentTabTitle = computed(() => {
  if (currentTab.value === 'models') return '模型与 API'
  if (currentTab.value === 'agents') return '智能体'
  if (currentTab.value === 'workbench') return '工作台'
  if (currentTab.value === 'workflow') return '工作流'
  if (currentTab.value === 'plugins') return '插件管理'
  if (currentTab.value === 'usage') return '用量统计'
  if (currentTab.value === 'permissions') return '用户权限管理'
  return ''
})

const persistModels = () => {
  try {
    configuredModels.value = saveConfiguredModelsToStorage(configuredModels.value)
    emit('models-updated', configuredModels.value)
  } catch (error) {
    console.error('保存模型配置失败:', error)
    alert(t('保存失败：浏览器本地存储不可用或空间不足'))
  }
}

const handleAgents = () => {
  currentTab.value = 'agents'
}

onMounted(async () => {
  console.log('ConfigPage mounted')
  await loadCurrentUser()
  await refreshModelConfigs()
  fillProviderDefaults()
  
  // 监听模型目录更新事件
  window.addEventListener('model-catalog-updated', handleModelCatalogUpdated)
})

onUnmounted(() => {
  window.removeEventListener('model-catalog-updated', handleModelCatalogUpdated)
})

const handleModelCatalogUpdated = async () => {
  await refreshModelConfigs()
}

const loadCurrentUser = async () => {
  try {
    const data = await getUserInfo()
    currentUser.value = data
  } catch (error) {
    console.error('获取当前用户信息失败:', error)
  }
}

const selectProvider = (providerId) => {
  selectedProvider.value = providerId
  resetProviderForm()
  fillProviderDefaults()
}

const resetProviderForm = () => {
  editingConfigId.value = null
  activateAfterSubmit.value = true
  providerForm.name = ''
  providerForm.provider = selectedProvider.value
  providerForm.api_url = ''
  providerForm.api_key = ''
  providerForm.model_name = ''
  providerForm.max_tokens = 2000
  providerForm.temperature = 0.7
  providerForm.top_p = 1.0
  providerForm.presence_penalty = 0.0
  providerForm.frequency_penalty = 0.0
}

const fillProviderDefaults = () => {
  const providerId = selectedProvider.value
  providerForm.provider = providerId
  providerForm.name = providerForm.name || `${currentProviderMeta.value?.name || providerId} 配置`

  if (providerId === 'deepseek') {
    providerForm.api_url = providerForm.api_url || 'https://api.deepseek.com/v1'
    providerForm.model_name = providerForm.model_name || 'deepseek-chat'
  } else if (providerId === 'siliconflow') {
    providerForm.api_url = providerForm.api_url || 'https://api.siliconflow.cn/v1'
    providerForm.model_name = providerForm.model_name || 'deepseek-ai/DeepSeek-R1'
  } else if (providerId === 'zhipu') {
    providerForm.api_url = providerForm.api_url || 'https://open.bigmodel.cn/api/paas/v4'
    providerForm.model_name = providerForm.model_name || 'glm-4'
  } else if (providerId === 'moonshot') {
    providerForm.api_url = providerForm.api_url || 'https://api.moonshot.cn/v1'
    providerForm.model_name = providerForm.model_name || 'moonshot-v1-8k'
  } else if (providerId === 'xfyun') {
    providerForm.api_url = providerForm.api_url || 'xfyun-websocket'
    providerForm.model_name = providerForm.model_name || 'spark'
  }
}

const normalizeConfigList = (data) => {
  if (Array.isArray(data)) return data
  if (Array.isArray(data?.results)) return data.results
  return []
}

const refreshModelConfigs = async () => {
  configsLoading.value = true
  configsError.value = ''
  try {
    const data = await getModelConfigs()
    modelConfigs.value = normalizeConfigList(data)
  } catch (e) {
    console.error('加载模型配置失败:', e)
    configsError.value = e?.response?.data?.error || e?.message || '加载失败'
  } finally {
    configsLoading.value = false
  }
}

const editProviderConfig = (cfg) => {
  if (!cfg?.id) return
  editingConfigId.value = cfg.id
  activateAfterSubmit.value = false
  providerForm.provider = cfg.provider
  providerForm.name = cfg.name || ''
  providerForm.api_url = cfg.api_url || ''
  providerForm.api_key = ''
  providerForm.model_name = cfg.model_name || ''
  providerForm.max_tokens = Number(cfg.max_tokens ?? 2000)
  providerForm.temperature = Number(cfg.temperature ?? 0.7)
  providerForm.top_p = Number(cfg.top_p ?? 1.0)
  providerForm.presence_penalty = Number(cfg.presence_penalty ?? 0.0)
  providerForm.frequency_penalty = Number(cfg.frequency_penalty ?? 0.0)
}

const cancelEdit = () => {
  editingConfigId.value = null
  activateAfterSubmit.value = true
  providerForm.api_key = ''
}

// 切换配置启用/停用状态
// 注意：后端会自动同步 ModelCatalog.is_visible，无需手动维护本地状态
const toggleProviderConfig = async (cfg) => {
  if (!cfg?.id) return

  try {
    if (cfg.is_active) {
      // 当前已启用，执行停用
      await deactivateModelConfig(cfg.id)
      await refreshModelConfigs()
      alert(`已停用：${cfg.name}`)
    } else {
      // 当前未启用，执行启用
      await activateModelConfig(cfg.id)
      await refreshModelConfigs()
      alert(`已启用：${cfg.name}`)
    }

    // 触发全局事件，通知聊天界面刷新模型列表
    // 后端已自动同步 ModelCatalog.is_visible，前端只需刷新可见模型列表
    window.dispatchEvent(new CustomEvent('model-catalog-updated'))
  } catch (e) {
    console.error('切换配置状态失败:', e)
    alert(t('操作失败: {message}', { message: e?.response?.data?.error || e?.message || t('未知错误') }))
  }
}

const deleteProviderConfig = async (cfg) => {
  if (!cfg?.id) return
  const ok = window.confirm(`确认删除配置「${cfg.name}」？`)
  if (!ok) return
  try {
    await deleteModelConfig(cfg.id)
    if (editingConfigId.value === cfg.id) cancelEdit()
    await refreshModelConfigs()
  } catch (e) {
    console.error('删除配置失败:', e)
    alert(t('删除失败: {message}', { message: e?.response?.data?.error || e?.message || t('未知错误') }))
  }
}

const submitProviderConfig = async (activateAfter) => {
  const payload = {
    name: providerForm.name,
    provider: selectedProvider.value,
    api_url: providerForm.api_url,
    model_name: providerForm.model_name,
    max_tokens: Number(providerForm.max_tokens ?? 2000),
    temperature: Number(providerForm.temperature ?? 0.7),
    top_p: Number(providerForm.top_p ?? 1.0),
    presence_penalty: Number(providerForm.presence_penalty ?? 0.0),
    frequency_penalty: Number(providerForm.frequency_penalty ?? 0.0)
  }

  if (providerForm.api_key) payload.api_key = providerForm.api_key

  try {
    if (editingConfigId.value) {
      const data = await axios.patch(`/api/model-configs/${editingConfigId.value}/`, payload)
      cancelEdit()
      await refreshModelConfigs()
      if (activateAfter) {
        const resultData = data?.data || { id: editingConfigId.value, ...payload }
        await activateModelConfig(resultData.id)
        await refreshModelConfigs()
        alert(`已启用：${resultData.name || payload.name}`)
        // 触发全局事件，通知聊天界面刷新模型列表
        window.dispatchEvent(new CustomEvent('model-catalog-updated'))
      }
      return
    }

    if (!payload.api_key) {
      alert(t('请填写 API Key'))
      return
    }

    const created = await createModelConfig({ ...payload, api_key: payload.api_key })
    providerForm.api_key = ''
    await refreshModelConfigs()
    if (activateAfter) {
      const createdId = created?.id ?? created?.data?.id
      if (createdId) {
        await activateModelConfig(createdId)
        await refreshModelConfigs()
        alert(`已启用：${payload.name}`)
        // 触发全局事件，通知聊天界面刷新模型列表
        window.dispatchEvent(new CustomEvent('model-catalog-updated'))
      }
    }
  } catch (e) {
    console.error('保存配置失败:', e)
    alert(t('保存失败: {message}', { message: e?.response?.data?.error || e?.message || t('未知错误') }))
  }
}

</script>

<style scoped>
.config-page {
  width: 100%;
  height: 100vh;
  display: flex;
  flex-direction: column;
  background: var(--bg-secondary);
}

.config-header {
  display: flex;
  align-items: center;
  padding: 16px 24px;
  background: var(--bg-primary);
  border-bottom: 1px solid var(--border-color);
  position: relative;
}

.config-header::after {
  content: '';
  position: absolute;
  left: 0;
  right: 0;
  bottom: -1px;
  height: 2px;
  background: var(--accent-gradient-90);
  opacity: 0.22;
}

.header-left {
  display: flex;
  align-items: center;
  gap: 16px;
}

.back-btn {
  width: 36px;
  height: 36px;
  border: none;
  background: var(--bg-tertiary);
  border-radius: 8px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--text-secondary);
  transition: all 0.2s;
}

.back-btn:hover {
  background: var(--hover-bg);
}

.back-btn svg {
  width: 20px;
  height: 20px;
}

.breadcrumb {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  color: var(--text-secondary);
}

.home-icon {
  width: 18px;
  height: 18px;
}

.separator {
  color: var(--text-tertiary);
}

.config-content {
  flex: 1;
  display: flex;
  overflow: hidden;
}

.config-sidebar {
  width: 280px;
  background: var(--bg-tertiary);
  border-right: 1px solid var(--border-color);
  padding: 16px;
  overflow-y: auto;
}

.sidebar-section {
  margin-bottom: 24px;
}

.sidebar-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 14px;
  cursor: pointer;
  transition: all 0.2s;
  color: var(--text-secondary);
  font-size: 14px;
  border-radius: 10px;
}

.sidebar-item:hover {
  background: var(--hover-bg);
  color: var(--text-primary);
}

.sidebar-item.active {
  background: var(--bg-primary);
  color: var(--accent-color);
  font-weight: 500;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.05);
}

.sidebar-item svg {
  width: 20px;
  height: 20px;
}

.config-main {
  flex: 1;
  overflow-y: auto;
  padding: 24px;
}

.models-page {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.provider-section {
  background: var(--bg-primary);
  border: 1px solid var(--border-color);
  border-radius: 16px;
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.provider-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
}

.provider-title h3 {
  margin: 0;
  font-size: 16px;
  color: var(--text-primary);
}

.provider-title p {
  margin: 6px 0 0;
  color: var(--text-tertiary);
  font-size: 13px;
}

.btn {
  border: 1px solid var(--border-color);
  background: var(--bg-primary);
  color: var(--text-secondary);
  padding: 8px 12px;
  border-radius: 10px;
  cursor: pointer;
  transition: all 0.2s;
  font-size: 13px;
  line-height: 1;
}

.btn:hover {
  background: var(--hover-bg);
  color: var(--text-primary);
}

.btn:disabled {
  cursor: not-allowed;
  opacity: 0.6;
}

.btn-primary {
  background: rgba(var(--accent-rgb), 0.14);
  border-color: rgba(var(--accent-rgb), 0.28);
  color: var(--accent-color);
}

.btn-primary:hover {
  background: rgba(var(--accent-rgb), 0.2);
}

.btn-ghost {
  background: var(--bg-tertiary);
}

.no-providers-notice {
  margin: 32px 0;
  padding: 24px;
  background: rgba(255, 193, 7, 0.08);
  border: 1px solid rgba(255, 193, 7, 0.25);
  border-radius: 12px;
  display: flex;
  align-items: center;
  gap: 14px;
  color: var(--text-primary);
}

.no-providers-notice svg {
  width: 28px;
  height: 28px;
  flex-shrink: 0;
  color: #f59e0b;
}

.no-providers-notice p {
  margin: 0;
  font-size: 14px;
  line-height: 1.6;
}

.provider-segment {
  display: flex;
  gap: 8px;
  padding: 6px;
  background: var(--bg-tertiary);
  border: 1px solid var(--border-color);
  border-radius: 14px;
  overflow-x: auto;
  scrollbar-width: none;
}

.provider-segment::-webkit-scrollbar {
  display: none;
}

.provider-chip {
  border: 1px solid transparent;
  background: transparent;
  border-radius: 12px;
  padding: 8px 10px;
  display: inline-flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
  transition: all 0.2s;
  color: var(--text-secondary);
  white-space: nowrap;
}

.provider-chip:hover {
  background: var(--hover-bg);
  color: var(--text-primary);
}

.provider-chip.active {
  background: var(--bg-primary);
  border-color: rgba(var(--accent-rgb), 0.24);
  color: var(--accent-color);
  box-shadow: 0 0 0 3px var(--focus-ring);
}

.provider-chip-icon {
  width: 18px;
  height: 18px;
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.provider-chip-name {
  font-weight: 600;
  font-size: 13px;
}

.provider-panel {
  display: grid;
  grid-template-columns: minmax(0, 0.92fr) minmax(0, 1.08fr);
  gap: 16px;
}

@media (max-width: 960px) {
  .provider-panel {
    grid-template-columns: 1fr;
  }
}

.panel-title-row {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 10px;
}

.panel-title-row h4 {
  margin: 0;
  font-size: 14px;
  color: var(--text-primary);
}

.panel-subtitle {
  font-size: 12px;
  color: var(--text-tertiary);
}

.provider-panel-left,
.provider-panel-right {
  border: 1px solid var(--border-color);
  border-radius: 14px;
  background: var(--bg-tertiary);
  padding: 14px;
  min-height: 240px;
}

.provider-loading,
.provider-empty {
  color: var(--text-tertiary);
  font-size: 13px;
  padding: 10px 0;
}

.provider-error {
  color: #ef4444;
  font-size: 13px;
  padding: 10px 0;
}

.provider-config-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.provider-config-item {
  background: var(--bg-primary);
  border: 1px solid var(--border-color);
  border-radius: 12px;
  padding: 12px;
  display: flex;
  gap: 12px;
  align-items: center;
  justify-content: space-between;
  transition: all 0.2s;
  cursor: pointer;
  outline: none;
}

.provider-config-item:hover {
  border-color: color-mix(in srgb, var(--accent-color) 35%, var(--border-color));
  background: color-mix(in srgb, rgba(var(--accent-rgb), 0.06) 70%, var(--bg-primary));
}

.provider-config-item:focus-visible {
  box-shadow: 0 0 0 3px var(--focus-ring);
}

.provider-config-item.active {
  border-color: rgba(var(--accent-rgb), 0.55);
  background: rgba(var(--accent-rgb), 0.04);
}

.provider-config-item.selected {
  border-color: rgba(var(--accent-rgb), 0.75);
  box-shadow: 0 0 0 3px var(--focus-ring);
}

.provider-config-main {
  min-width: 0;
  flex: 1;
}

.provider-config-top {
  display: flex;
  align-items: center;
  gap: 8px;
  min-width: 0;
}

.provider-config-title {
  font-weight: 650;
  color: var(--text-primary);
  font-size: 13px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.provider-config-sub {
  margin-top: 6px;
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
}

.muted {
  color: var(--text-tertiary);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.dot {
  color: var(--text-tertiary);
}

.mono {
  font-family: ui-monospace, SFMono-Regular, Menlo, Monaco, Consolas, "Liberation Mono", "Courier New", monospace;
  color: var(--text-tertiary);
}

.provider-config-url {
  margin-top: 8px;
  font-size: 12px;
  color: var(--text-tertiary);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.provider-config-actions {
  display: flex;
  flex-direction: row;
  align-items: center;
  gap: 10px;
  flex-shrink: 0;
}

.provider-config-toggle {
  display: flex;
  align-items: center;
  justify-content: flex-end;
  gap: 10px;
  padding: 6px 10px;
  border-radius: 12px;
  border: 1px solid var(--border-color);
  background: var(--bg-primary);
}

.provider-config-toggle-label {
  font-size: 12px;
  color: var(--text-tertiary);
  white-space: nowrap;
}

.status-dot {
  width: 8px;
  height: 8px;
  border-radius: 999px;
  background: color-mix(in srgb, var(--text-tertiary) 35%, transparent);
  flex-shrink: 0;
}

.status-dot.on {
  background: color-mix(in srgb, #22c55e 70%, transparent);
}

.badge {
  background: rgba(var(--accent-rgb), 0.14);
  color: var(--accent-color);
  border-color: rgba(var(--accent-rgb), 0.4);
  display: inline-flex;
  align-items: center;
  padding: 2px 8px;
  border-radius: 999px;
  border: 1px solid transparent;
  font-size: 12px;
  flex-shrink: 0;
}

.badge-ghost {
  background: var(--bg-tertiary);
  color: var(--text-secondary);
  border-color: var(--border-color);
}

.icon-btn {
  width: 34px;
  height: 34px;
  border-radius: 10px;
  border: 1px solid var(--border-color);
  background: var(--bg-primary);
  color: var(--text-tertiary);
  display: inline-flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.2s;
}

.icon-btn:hover {
  background: var(--hover-bg);
  color: var(--text-secondary);
}

.icon-btn svg {
  width: 18px;
  height: 18px;
}

.icon-btn.danger {
  background: color-mix(in srgb, var(--danger-color) 10%, transparent);
  border-color: color-mix(in srgb, var(--danger-color) 26%, var(--border-color));
  color: var(--danger-color);
}

.icon-btn.danger:hover {
  background: color-mix(in srgb, var(--danger-color) 16%, transparent);
}

.provider-form {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.form-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
}

.form-field {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.form-field.full {
  grid-column: 1 / -1;
}

.form-field span {
  font-size: 12px;
  color: var(--text-secondary);
}

.form-field input {
  border: 1px solid var(--border-color);
  background: var(--bg-primary);
  color: var(--text-primary);
  border-radius: 10px;
  padding: 10px 12px;
  outline: none;
  transition: all 0.2s;
  font-size: 13px;
}

.form-field input:focus {
  border-color: var(--accent-color);
  box-shadow: 0 0 0 3px var(--focus-ring);
}

.form-actions {
  display: flex;
  gap: 10px;
  align-items: center;
  flex-wrap: wrap;
}

.inline-toggle {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  padding: 7px 10px;
  border: 1px solid var(--border-color);
  background: var(--bg-primary);
  border-radius: 12px;
  color: var(--text-secondary);
  font-size: 13px;
}

.advanced {
  border: 1px solid var(--border-color);
  background: var(--bg-primary);
  border-radius: 12px;
  padding: 10px 12px;
}

.advanced summary {
  cursor: pointer;
  color: var(--text-secondary);
  font-size: 13px;
  font-weight: 600;
  list-style: none;
}

.advanced summary::-webkit-details-marker {
  display: none;
}

.advanced summary::after {
  content: '›';
  float: right;
  transform: rotate(90deg);
  color: var(--text-tertiary);
  transition: transform 0.18s ease;
}

.advanced[open] summary::after {
  transform: rotate(-90deg);
}

.advanced .form-grid {
  margin-top: 10px;
}

.agents-tabs {
  display: inline-flex;
  gap: 6px;
  padding: 6px;
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-radius: 12px;
  margin-bottom: 16px;
}

.agents-tab {
  border: none;
  background: transparent;
  padding: 8px 12px;
  border-radius: 10px;
  cursor: pointer;
  color: var(--text-secondary);
  font-size: 13px;
  font-weight: 600;
  transition: all 0.2s;
}

.agents-tab:hover {
  background: var(--hover-bg);
  color: var(--text-primary);
}

.agents-tab.active {
  background: var(--bg-primary);
  color: var(--accent-color);
  box-shadow: 0 1px 0 rgba(0, 0, 0, 0.02);
}

.agents-panel {
  flex: 1;
  min-height: 0;
}

@media (max-width: 768px) {
  .config-sidebar {
    display: none;
  }

  .config-main {
    padding: 20px;
  }
}
</style>
