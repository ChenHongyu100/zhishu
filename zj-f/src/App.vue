<template>
  <div class="app-container">
    <!-- 登录页面 -->
    <Login v-if="!isAuthenticated" @login-success="handleLoginSuccess" />

    <!-- 主内容区 -->
    <div v-else class="content-wrapper">
      <!-- 侧边栏 -->
      <Transition name="sidebar-slide">
        <Sidebar
          v-if="showSidebar"
          :conversations="conversations"
          :currentConversationId="currentConversationId"
          :currentUser="currentUser"
          @new-chat="handleNewChat"
          @select-conversation="handleSelectConversation"
          @delete-conversation="handleDeleteConversation"
          @toggle-sidebar="toggleSidebar"
          @logout="handleLogout"
        />
      </Transition>

      <!-- 主内容区域 -->
      <main class="main-content">
        <!-- 对话页面 -->
        <ChatInterface
          v-if="currentRoute === 'chat'"
          :conversationId="currentConversationId"
          :initialMessages="getCurrentMessages()"
          :showSidebar="showSidebar"
          :knowledgeBases="knowledgeBases"
          :availableModels="availableModels"
          @message-sent="handleMessageSent"
          @messages-updated="handleMessagesUpdated"
          @toggle-sidebar="toggleSidebar"
          @new-chat="handleNewChat"
        />

        <!-- 智能体工作台 -->
        <AgentWorkbench v-else-if="currentRoute === 'workbench'" />

        <!-- 智能体构建器 -->
        <AgentBuilder v-else-if="currentRoute === 'agentBuilder'" />

        <!-- 工作流编辑器 -->
        <WorkflowEditor v-else-if="currentRoute === 'workflow'" />

        <!-- 插件管理 -->
        <PluginManagement v-else-if="currentRoute === 'plugins'" />

        <!-- 知识库管理 -->
        <KnowledgeBase
          v-else-if="currentRoute === 'knowledge'"
          :initial-kbs="knowledgeBases"
          @update-kbs="updateKnowledgeBases"
        />

        <!-- 配置页面 -->
        <ConfigPage
          v-else-if="currentRoute === 'config'"
          :knowledge-bases="knowledgeBases"
          @models-updated="handleModelsUpdated"
          @update-kbs="updateKnowledgeBases"
        />
      </main>
    </div>
  </div>
</template>

<script setup>
import { onMounted, onUnmounted, ref, watch, computed } from 'vue'
import Sidebar from './components/Sidebar.vue'
import ChatInterface from './components/ChatInterface.vue'
import ConfigPage from './components/ConfigPage.vue'
import KnowledgeBase from './components/KnowledgeBase.vue'
import Login from './components/Login.vue'
import AgentWorkbench from './components/AgentWorkbench.vue'
import AgentBuilder from './components/AgentBuilder.vue'
import WorkflowEditor from './components/WorkflowEditor.vue'
import PluginManagement from './components/PluginManagement.vue'
import { getKnowledgeBases, getUserAvailableModels, logout } from './api/index.js'
import { BUILTIN_MODELS, loadConfiguredModelsFromStorage, saveConfiguredModelsToStorage, migrateModelStorage, ensureBuiltinModelsInStorage } from './utils/models.js'
import router, { routerState } from './router'

const isAuthenticated = ref(false)
const currentUser = ref(null)
const showSidebar = ref(true)

const conversations = ref([])
const currentConversationId = ref(null)
const conversationData = ref({})
const knowledgeBases = ref([])

// 当前路由
const currentRoute = computed(() => routerState.currentRoute)

// 可用的模型列表（仅启用）
const availableModels = ref(BUILTIN_MODELS.filter(model => model.status === 'active'))
const visibleModelIds = ref(null)
const serverAvailableModels = ref(null)

const isAllowedModel = (modelId) => {
  // 如果没有可见模型列表（未加载或加载失败），允许所有模型
  if (!visibleModelIds.value || visibleModelIds.value.length === 0) return true
  // 自定义模型总是允许的
  if (String(modelId).startsWith('custom_')) return true
  // 检查模型是否在可见列表中
  return visibleModelIds.value.includes(modelId)
}

const applyVisibilityFilter = (models) => {
  return (Array.isArray(models) ? models : [])
    .filter(model => model.status === 'active')
    .filter(model => isAllowedModel(model.id))
}

// 检查用户是否已登录
const checkAuth = () => {
  const token = sessionStorage.getItem('access_token')
  const user = sessionStorage.getItem('user')

  if (!token) {
    isAuthenticated.value = false
    currentUser.value = null
    return
  }

  isAuthenticated.value = true
  if (!user) {
    currentUser.value = null
    return
  }

  try {
    currentUser.value = JSON.parse(user)
  } catch (e) {
    console.warn('解析用户信息失败，已忽略并清理缓存', e)
    sessionStorage.removeItem('user')
    currentUser.value = null
  }
}

checkAuth()

// 处理登录成功
const handleLoginSuccess = (user) => {
  isAuthenticated.value = true
  currentUser.value = user
  migrateModelStorage()
  loadFromStorage()
  refreshVisibleModels().finally(() => loadModelsFromStorage())
  refreshKnowledgeBases()
}

// 处理登出
const handleLogout = async () => {
  try {
    await logout()
  } catch (error) {
    console.error('Logout error:', error)
  } finally {
    sessionStorage.removeItem('access_token')
    sessionStorage.removeItem('refresh_token')
    sessionStorage.removeItem('user')
    isAuthenticated.value = false
    currentUser.value = null
  }
}

const handleNewChat = () => {
  const newId = Date.now()
  currentConversationId.value = newId
  conversationData.value[newId] = []
}

const handleSelectConversation = (id) => {
  currentConversationId.value = id
}

const getCurrentMessages = () => {
  return conversationData.value[currentConversationId.value] || []
}

const handleMessageSent = (message) => {
  let conv = conversations.value.find(c => c.id === currentConversationId.value)

  if (!conv) {
    conv = {
      id: currentConversationId.value,
      title: generateTitle(message),
      lastMessage: message,
      time: new Date(),
      messageCount: 1
    }
    conversations.value.unshift(conv)
  } else {
    conv.lastMessage = message
    conv.time = new Date()
    if (conv.messageCount === 0) {
      conv.title = generateTitle(message)
    }
    conv.messageCount++
  }
}

const handleMessagesUpdated = (messages) => {
  conversationData.value[currentConversationId.value] = messages

  const conv = conversations.value.find(c => c.id === currentConversationId.value)
  if (conv) {
    conv.messageCount = messages.length
    if (messages.length > 0) {
      const lastMsg = messages[messages.length - 1]
      if (lastMsg.type === 'user') {
        conv.lastMessage = lastMsg.text
        conv.time = new Date()
      }
    }
  }
}

const handleDeleteConversation = (id) => {
  const index = conversations.value.findIndex(c => c.id === id)
  if (index !== -1) {
    conversations.value.splice(index, 1)
    delete conversationData.value[id]

    if (id === currentConversationId.value) {
      if (conversations.value.length > 0) {
        currentConversationId.value = conversations.value[0].id
      } else {
        handleNewChat()
      }
    }
  }
}

const generateTitle = (message) => {
  const plainText = message.replace(/<[^>]*>/g, '')
  const cleanText = plainText.replace(/[\u{1F300}-\u{1F9FF}]/gu, '').trim()

  if (cleanText.length === 0) return '新对话'
  if (cleanText.length <= 20) return cleanText
  return cleanText.substring(0, 20) + '...'
}

watch(conversationData, (newData) => {
  localStorage.setItem('conversationData', JSON.stringify(newData))
}, { deep: true })

watch(conversations, (newConv) => {
  const convToSave = newConv.map(conv => ({
    ...conv,
    time: conv.time instanceof Date ? conv.time.toISOString() : conv.time
  }))
  localStorage.setItem('conversations', JSON.stringify(convToSave))
}, { deep: true })

const loadFromStorage = () => {
  const savedConversations = localStorage.getItem('conversations')
  const savedData = localStorage.getItem('conversationData')

  if (savedConversations) {
    try {
      const parsed = JSON.parse(savedConversations)
      conversations.value = parsed.map(conv => ({
        ...conv,
        time: conv.time ? new Date(conv.time) : new Date()
      }))
    } catch (e) {
      console.error('解析对话列表失败:', e)
      conversations.value = []
    }
  }

  if (savedData) {
    try {
      conversationData.value = JSON.parse(savedData)
    } catch (e) {
      console.error('解析对话数据失败:', e)
      conversationData.value = {}
    }
  }

  if (conversations.value.length > 0) {
    currentConversationId.value = conversations.value[0].id
  } else {
    handleNewChat()
  }
}

const toggleSidebar = () => {
  showSidebar.value = !showSidebar.value
}

const updateKnowledgeBases = (kbs) => {
  knowledgeBases.value = kbs
}

const refreshKnowledgeBases = async () => {
  try {
    const data = await getKnowledgeBases()
    const normalized = Array.isArray(data) ? data : Array.isArray(data?.results) ? data.results : []
    knowledgeBases.value = normalized
  } catch (error) {
    console.error('加载知识库列表失败:', error)
  }
}

const handleModelsUpdated = (models) => {
  // 模型配置更新后，刷新可用模型列表
  refreshVisibleModels()
}

const loadModelsFromStorage = () => {
  // 不再从本地存储加载模型，完全依赖服务器返回的模型列表
  if (Array.isArray(serverAvailableModels.value) && serverAvailableModels.value.length > 0) {
    availableModels.value = serverAvailableModels.value
  }
}

const refreshVisibleModels = async () => {
  try {
    const data = await getUserAvailableModels()
    const list = Array.isArray(data) ? data : Array.isArray(data?.results) ? data.results : []
    const normalized = list
      .map((m) => ({
        id: String(m?.id ?? '').trim(),
        name: String(m?.name ?? '').trim(),
        provider: String(m?.provider ?? '').trim(),
        icon: m?.icon ?? 'custom',
        description: String(m?.description ?? '').trim(),
        sort_order: Number.isFinite(m?.sort_order) ? m.sort_order : 0,
        status: 'active'
      }))
      .filter((m) => !!m.id)
      .sort((a, b) => {
        if ((a.sort_order ?? 0) !== (b.sort_order ?? 0)) return (a.sort_order ?? 0) - (b.sort_order ?? 0)
        return String(a.id).localeCompare(String(b.id))
      })

    serverAvailableModels.value = normalized
    visibleModelIds.value = normalized.map(m => m.id)
    availableModels.value = normalized
  } catch (e) {
    console.warn('加载可用模型列表失败，已降级为本地配置', e)
    visibleModelIds.value = null
    serverAvailableModels.value = null
  }
}

// 监听路由变化，控制侧边栏显示
watch(currentRoute, (newRoute) => {
  // 配置页面、知识库页面不显示侧边栏
  showSidebar.value = !['config', 'knowledge'].includes(newRoute)
})

onMounted(() => {
  if (isAuthenticated.value) {
    refreshVisibleModels().finally(() => loadModelsFromStorage())
    refreshKnowledgeBases()
  }

  window.addEventListener('model-catalog-updated', onCatalogUpdated)
})

const onCatalogUpdated = () => {
  if (!isAuthenticated.value) return
  refreshVisibleModels()
}

onUnmounted(() => {
  window.removeEventListener('model-catalog-updated', onCatalogUpdated)
})
</script>

<style scoped>
.app-container {
  width: 100%;
  height: 100vh;
  display: flex;
  flex-direction: column;
  background: var(--bg-secondary);
  overflow: hidden;
}

.content-wrapper {
  flex: 1;
  display: flex;
  overflow: hidden;
}

.main-content {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

/* 侧边栏抽屉动画 */
.sidebar-slide-enter-active {
  transition: transform 0.3s cubic-bezier(0.16, 1, 0.3, 1);
  will-change: transform;
}

.sidebar-slide-leave-active {
  transition: transform 0.25s cubic-bezier(0.7, 0, 0.84, 0);
  will-change: transform;
}

.sidebar-slide-enter-from,
.sidebar-slide-leave-to {
  transform: translateX(-100%);
}
</style>
