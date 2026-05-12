<template>
  <div class="plugin-management-container">
    <!-- 页面头部 -->
    <header class="management-header">
      <div class="header-content">
        <h1 class="page-title">{{ t('plugins.title') }}</h1>
        <p class="page-description">{{ t('plugins.description') }}</p>
      </div>
      <div class="header-actions">
        <div class="search-box">
          <svg viewBox="0 0 24 24" fill="none">
            <path d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
          </svg>
          <input
            v-model="searchQuery"
            type="text"
            :placeholder="t('plugins.searchPlaceholder')"
          />
        </div>
        <button class="btn-primary" @click="handleInstallPlugin">
          <svg viewBox="0 0 24 24" fill="none">
            <path d="M12 5v14m-7-7h14" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
          </svg>
          <span>{{ t('plugins.install') }}</span>
        </button>
      </div>
    </header>

    <!-- 标签页 -->
	    <div class="tabs-section">
	      <button
	        v-for="tab in tabs"
	        :key="tab.value"
        class="tab-btn"
        :class="{ active: currentTab === tab.value }"
        @click="currentTab = tab.value"
      >
	        <svg class="tab-icon" viewBox="0 0 24 24" fill="none">
	          <path v-for="(path, i) in getTabIconPaths(tab.icon)" :key="i" :d="path" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
	        </svg>
	        <span>{{ t(tab.labelKey) }}</span>
	        <span class="tab-badge" v-if="tab.count">{{ tab.count }}</span>
	      </button>
	    </div>

    <!-- 插件列表 -->
    <div class="plugins-content">
      <!-- 已安装插件 -->
      <div v-if="currentTab === 'installed'" class="plugins-grid">
        <div
          v-for="plugin in filteredInstalledPlugins"
          :key="plugin.id"
          class="plugin-card installed"
        >
          <div class="plugin-header">
            <div class="plugin-icon" :style="{ background: plugin.color }">
              <span v-html="plugin.icon"></span>
            </div>
            <div class="plugin-status" :class="{ active: plugin.enabled }">
              {{ plugin.enabled ? t('plugins.enabled') : t('plugins.disabled') }}
            </div>
          </div>
          <div class="plugin-body">
            <h3 class="plugin-name">{{ plugin.name }}</h3>
            <p class="plugin-description">{{ plugin.description }}</p>
            <div class="plugin-meta">
              <span class="plugin-version">{{ t('plugins.version') }} {{ plugin.version }}</span>
              <span class="plugin-author">{{ plugin.author }}</span>
            </div>
          </div>
          <div class="plugin-actions">
            <button
              class="action-btn"
              :class="{ active: plugin.enabled }"
              @click="togglePlugin(plugin)"
            >
              <svg viewBox="0 0 24 24" fill="none">
                <path
                  :d="plugin.enabled ? 'M6 18L18 6M6 6l12 12' : 'M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z'"
                  stroke="currentColor"
                  stroke-width="2"
                  stroke-linecap="round"
                />
              </svg>
              {{ plugin.enabled ? t('plugins.disable') : t('plugins.enable') }}
            </button>
            <button class="action-btn" @click="configurePlugin(plugin)">
              <svg viewBox="0 0 24 24" fill="none">
                <path d="M10.325 4.317c.426-1.756 2.924-1.756 3.35 0a1.724 1.724 0 002.573 1.066c1.543-.94 3.31.826 2.37 2.37a1.724 1.724 0 001.065 2.572c1.756.426 1.756 2.924 0 3.35a1.724 1.724 0 00-1.066 2.573c.94 1.543-.826 3.31-2.37 2.37a1.724 1.724 0 00-2.572 1.065c-.426 1.756-2.924 1.756-3.35 0a1.724 1.724 0 00-2.573-1.066c-1.543.94-3.31-.826-2.37-2.37a1.724 1.724 0 00-1.065-2.572c-1.756-.426-1.756-2.924 0-3.35a1.724 1.724 0 001.066-2.573c-.94-1.543.826-3.31 2.37-2.37.996.608 2.296.07 2.572-1.065z" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
              </svg>
              {{ t('plugins.config') }}
            </button>
            <button class="action-btn danger" @click="uninstallPlugin(plugin)">
              <svg viewBox="0 0 24 24" fill="none">
                <path d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
              </svg>
              {{ t('plugins.uninstall') }}
            </button>
          </div>
        </div>
      </div>

      <!-- 插件市场 -->
      <div v-else-if="currentTab === 'marketplace'" class="plugins-grid">
        <div
          v-for="plugin in filteredMarketplacePlugins"
          :key="plugin.id"
          class="plugin-card marketplace"
        >
          <div class="plugin-header">
            <div class="plugin-icon" :style="{ background: plugin.color }">
              <span v-html="plugin.icon"></span>
            </div>
            <div class="plugin-rating">
              <svg viewBox="0 0 24 24" fill="currentColor">
                <path d="M12 2l3.09 6.26L22 9.27l-5 4.87 1.18 6.88L12 17.77l-6.18 3.25L7 14.14 2 9.27l6.91-1.01L12 2z"/>
              </svg>
              {{ plugin.rating }}
            </div>
          </div>
          <div class="plugin-body">
            <h3 class="plugin-name">{{ plugin.name }}</h3>
            <p class="plugin-description">{{ plugin.description }}</p>
            <div class="plugin-stats">
              <span class="stat-item">
                <svg viewBox="0 0 24 24" fill="none">
                  <path d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" stroke="currentColor" stroke-width="2"/>
                  <path d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" stroke="currentColor" stroke-width="2"/>
                </svg>
                {{ formatNumber(plugin.downloads) }}
              </span>
              <span class="stat-item">
                <svg viewBox="0 0 24 24" fill="none">
                  <path d="M4.318 6.318a4.5 4.5 0 000 6.364L12 20.364l7.682-7.682a4.5 4.5 0 00-6.364-6.364L12 7.636l-1.318-1.318a4.5 4.5 0 00-6.364 0z" stroke="currentColor" stroke-width="2"/>
                </svg>
                {{ plugin.likes }}
              </span>
            </div>
          </div>
          <div class="plugin-actions">
            <button
              v-if="isPluginInstalled(plugin.id)"
              class="action-btn secondary"
              disabled
            >
              <svg viewBox="0 0 24 24" fill="none">
                <path d="M5 13l4 4L19 7" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
              </svg>
              {{ t('plugins.installed') }}
            </button>
            <button
              v-else
              class="action-btn primary"
              @click="installPlugin(plugin)"
            >
              <svg viewBox="0 0 24 24" fill="none">
                <path d="M12 5v14m-7-7h14" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
              </svg>
              {{ t('plugins.install') }}
            </button>
          </div>
        </div>
      </div>

      <!-- 开发者工具 -->
      <div v-else-if="currentTab === 'developer'" class="developer-section">
        <div class="developer-card">
          <div class="developer-icon">
            <svg viewBox="0 0 24 24" fill="none">
              <path d="M10 20l4-16m4 4l4 4-4 4M6 16l-4-4 4-4" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </div>
          <h3>{{ t('plugins.createPlugin') }}</h3>
          <p>{{ t('plugins.createPluginDesc') }}</p>
          <button class="btn-primary" @click="handleCreatePlugin">
            <svg viewBox="0 0 24 24" fill="none">
              <path d="M12 5v14m-7-7h14" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            </svg>
            <span>{{ t('plugins.create') }}</span>
          </button>
        </div>

        <div class="developer-info">
          <h4>{{ t('plugins.pluginDevGuide') }}</h4>
          <ul>
            <li>{{ t('plugins.devGuide1') }}</li>
            <li>{{ t('plugins.devGuide2') }}</li>
            <li>{{ t('plugins.devGuide3') }}</li>
          </ul>
          <a href="#" class="doc-link">
            <svg viewBox="0 0 24 24" fill="none">
              <path d="M12 14l9-5-9-5-9 5 9 5z" stroke="currentColor" stroke-width="2"/>
              <path d="M12 14l6.16-3.422a12.083 12.083 0 01.665 6.479A11.952 11.952 0 0012 20.055a11.952 11.952 0 00-6.824-2.998 12.078 12.078 0 01.665-6.479L12 14z" stroke="currentColor" stroke-width="2"/>
            </svg>
            {{ t('plugins.viewDocs') }}
          </a>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useLanguage } from '../composables/useLanguage'
import { iconPaths } from '../composables/useIcons'

const { t } = useLanguage()

// 搜索查询
const searchQuery = ref('')

// 当前标签
const currentTab = ref('installed')

// 标签配置
const tabs = [
  {
    value: 'installed',
    labelKey: 'plugins.tabInstalled',
    icon: 'plugin',
    count: 0
  },
  {
    value: 'marketplace',
    labelKey: 'plugins.tabMarketplace',
    icon: 'template',
    count: null
  },
  {
    value: 'developer',
    labelKey: 'plugins.tabDeveloper',
    icon: 'edit',
    count: null
  }
]

// 已安装插件列表
const installedPlugins = ref([
  {
    id: 'web-search',
    name: '网络搜索',
    description: '集成多个搜索引擎，提供实时网络搜索功能',
    icon: '<svg viewBox="0 0 24 24" fill="none"><path d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z" stroke="white" stroke-width="2" stroke-linecap="round"/></svg>',
    color: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)',
    version: '1.2.0',
    author: '官方',
    enabled: true
  },
  {
    id: 'code-executor',
    name: '代码执行',
    description: '安全的沙箱环境，支持多种编程语言的代码执行',
    icon: '<svg viewBox="0 0 24 24" fill="none"><path d="M10 20l4-16m4 4l4 4-4 4M6 16l-4-4 4-4" stroke="white" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    color: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)',
    version: '2.0.1',
    author: '官方',
    enabled: false
  },
  {
    id: 'data-visualization',
    name: '数据可视化',
    description: '将数据转换为图表，支持多种图表类型',
    icon: '<svg viewBox="0 0 24 24" fill="none"><path d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" stroke="white" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    color: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)',
    version: '1.5.0',
    author: '官方',
    enabled: true
  }
])

// 插件市场列表
const marketplacePlugins = ref([
  {
    id: 'weather',
    name: '天气查询',
    description: '获取全球各地的实时天气信息和预报',
    icon: '<svg viewBox="0 0 24 24" fill="none"><path d="M3 15a4 4 0 004 4h9a5 5 0 10-.1-9.999 5.002 5.002 0 10-9.78 2.096A4.001 4.001 0 003 15z" stroke="white" stroke-width="2"/></svg>',
    color: 'linear-gradient(135deg, #43e97b 0%, #38f9d7 100%)',
    version: '1.0.0',
    rating: 4.8,
    downloads: 12580,
    likes: 342
  },
  {
    id: 'calendar',
    name: '日历集成',
    description: '管理日程安排，支持多个日历服务',
    icon: '<svg viewBox="0 0 24 24" fill="none"><path d="M8 7V3m8 4V3m-9 8h10M5 21h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v12a2 2 0 002 2z" stroke="white" stroke-width="2" stroke-linecap="round"/></svg>',
    color: 'linear-gradient(135deg, #fa709a 0%, #fee140 100%)',
    version: '2.1.0',
    rating: 4.6,
    downloads: 8942,
    likes: 256
  },
  {
    id: 'email',
    name: '邮件助手',
    description: '智能邮件处理，支持发送、接收和分类',
    icon: '<svg viewBox="0 0 24 24" fill="none"><path d="M3 8l7.89 5.26a2 2 0 002.22 0L21 8M5 19h14a2 2 0 002-2V7a2 2 0 00-2-2H5a2 2 0 00-2 2v10a2 2 0 002 2z" stroke="white" stroke-width="2" stroke-linecap="round"/></svg>',
    color: 'linear-gradient(135deg, #30cfd0 0%, #330867 100%)',
    version: '1.3.0',
    rating: 4.7,
    downloads: 15670,
    likes: 489
  },
  {
    id: 'file-converter',
    name: '文件转换',
    description: '支持多种文件格式之间的转换',
    icon: '<svg viewBox="0 0 24 24" fill="none"><path d="M7 16a4 4 0 01-.88-7.903A5 5 0 1115.9 6L16 6a5 5 0 011 9.9M15 13l-3-3m0 0l-3 3m3-3v12" stroke="white" stroke-width="2" stroke-linecap="round"/></svg>',
    color: 'linear-gradient(135deg, #a8edea 0%, #fed6e3 100%)',
    version: '1.8.0',
    rating: 4.5,
    downloads: 6780,
    likes: 178
  }
])

// 更新已安装插件数量
tabs[0].count = installedPlugins.value.length

// 过滤后的已安装插件
const filteredInstalledPlugins = computed(() => {
  if (!searchQuery.value) return installedPlugins.value
  return installedPlugins.value.filter(p =>
    p.name.toLowerCase().includes(searchQuery.value.toLowerCase()) ||
    p.description.toLowerCase().includes(searchQuery.value.toLowerCase())
  )
})

// 过滤后的市场插件
const filteredMarketplacePlugins = computed(() => {
  if (!searchQuery.value) return marketplacePlugins.value
  return marketplacePlugins.value.filter(p =>
    p.name.toLowerCase().includes(searchQuery.value.toLowerCase()) ||
    p.description.toLowerCase().includes(searchQuery.value.toLowerCase())
  )
})

// 检查插件是否已安装
const isPluginInstalled = (pluginId) => {
  return installedPlugins.value.some(p => p.id === pluginId)
}

// 获取标签图标路径
const getTabIconPaths = (iconName) => {
  return iconPaths[iconName]?.paths || []
}

// 格式化数字
const formatNumber = (num) => {
  if (num >= 10000) {
    return (num / 1000).toFixed(1) + 'k'
  }
  return num.toString()
}

// 切换插件启用状态
const togglePlugin = (plugin) => {
  plugin.enabled = !plugin.enabled
  // TODO: 调用 API 更新插件状态
}

// 配置插件
const configurePlugin = (plugin) => {
  console.log('配置插件:', plugin)
  // TODO: 打开配置对话框
}

// 卸载插件
const uninstallPlugin = (plugin) => {
  if (confirm(t('plugins.uninstallConfirm', { name: plugin.name }))) {
    const index = installedPlugins.value.findIndex(p => p.id === plugin.id)
    if (index > -1) {
      installedPlugins.value.splice(index, 1)
      tabs[0].count = installedPlugins.value.length
    }
    // TODO: 调用 API 卸载插件
  }
}

// 安装插件
const installPlugin = (plugin) => {
  console.log('安装插件:', plugin)
  // TODO: 调用 API 安装插件
  installedPlugins.value.push({
    ...plugin,
    enabled: true,
    author: '社区'
  })
  tabs[0].count = installedPlugins.value.length
}

// 安装新插件
const handleInstallPlugin = () => {
  console.log('从本地安装插件')
  // TODO: 打开文件选择对话框
}

// 创建插件
const handleCreatePlugin = () => {
  console.log('创建新插件')
  // TODO: 打开插件创建向导
}

onMounted(() => {
  // TODO: 从服务器加载插件列表
})
</script>

<style scoped>
.plugin-management-container {
  height: 100%;
  display: flex;
  flex-direction: column;
  padding: 24px;
  overflow: hidden;
}

.management-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 24px;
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

.header-actions {
  display: flex;
  gap: 16px;
  align-items: center;
}

.search-box {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px 16px;
  background: var(--bg-primary);
  border: 1px solid var(--border-color);
  border-radius: 10px;
  transition: all 0.2s;
}

.search-box:focus-within {
  border-color: var(--accent-color);
  box-shadow: 0 0 0 3px var(--accent-bg);
}

.search-box svg {
  width: 18px;
  height: 18px;
  color: var(--text-tertiary);
}

.search-box input {
  border: none;
  background: transparent;
  outline: none;
  font-size: 14px;
  color: var(--text-primary);
  width: 240px;
}

.search-box input::placeholder {
  color: var(--text-tertiary);
}

.btn-primary {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 20px;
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

/* 标签页 */
.tabs-section {
  display: flex;
  gap: 8px;
  margin-bottom: 24px;
  padding-bottom: 16px;
  border-bottom: 1px solid var(--border-color);
}

.tab-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 16px;
  background: transparent;
  border: none;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 500;
  color: var(--text-secondary);
  cursor: pointer;
  transition: all 0.2s;
}

.tab-btn:hover {
  background: var(--hover-bg);
  color: var(--text-primary);
}

.tab-btn.active {
  background: var(--accent-bg);
  color: var(--accent-color);
}

.tab-icon {
  width: 18px;
  height: 18px;
}

.tab-badge {
  padding: 2px 8px;
  background: var(--bg-secondary);
  border-radius: 12px;
  font-size: 12px;
  color: var(--text-tertiary);
}

/* 插件内容 */
.plugins-content {
  flex: 1;
  overflow-y: auto;
}

.plugins-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(320px, 1fr));
  gap: 20px;
}

.plugin-card {
  background: var(--bg-primary);
  border: 1px solid var(--border-color);
  border-radius: 12px;
  overflow: hidden;
  transition: all 0.2s;
}

.plugin-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.1);
}

.plugin-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  padding: 20px;
}

.plugin-icon {
  width: 56px;
  height: 56px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.plugin-icon svg {
  width: 28px;
  height: 28px;
}

.plugin-status {
  padding: 4px 10px;
  border-radius: 12px;
  font-size: 12px;
  font-weight: 600;
  background: var(--bg-tertiary);
  color: var(--text-tertiary);
}

.plugin-status.active {
  background: rgba(68, 227, 123, 0.1);
  color: #44e37b;
}

.plugin-rating {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
}

.plugin-rating svg {
  width: 16px;
  height: 16px;
  color: #fbbf24;
}

.plugin-body {
  padding: 0 20px 20px;
}

.plugin-name {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 8px 0;
}

.plugin-description {
  font-size: 14px;
  color: var(--text-secondary);
  line-height: 1.5;
  margin: 0 0 16px 0;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.plugin-meta {
  display: flex;
  gap: 16px;
}

.plugin-version, .plugin-author {
  font-size: 12px;
  color: var(--text-tertiary);
}

.plugin-stats {
  display: flex;
  gap: 16px;
}

.stat-item {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
  color: var(--text-tertiary);
}

.stat-item svg {
  width: 14px;
  height: 14px;
}

.plugin-actions {
  display: flex;
  padding: 16px 20px;
  border-top: 1px solid var(--border-color);
  gap: 8px;
}

.action-btn {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  padding: 8px 12px;
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-radius: 8px;
  font-size: 13px;
  font-weight: 500;
  color: var(--text-primary);
  cursor: pointer;
  transition: all 0.2s;
}

.action-btn:hover {
  background: var(--hover-bg);
}

.action-btn.active {
  background: var(--accent-bg);
  color: var(--accent-color);
  border-color: var(--accent-color);
}

.action-btn.primary {
  background: var(--accent-color);
  border-color: var(--accent-color);
  color: white;
}

.action-btn.primary:hover {
  opacity: 0.9;
}

.action-btn.secondary {
  background: var(--bg-tertiary);
  color: var(--text-tertiary);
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

/* 开发者区域 */
.developer-section {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
  gap: 24px;
}

.developer-card {
  background: var(--bg-primary);
  border: 1px solid var(--border-color);
  border-radius: 12px;
  padding: 32px;
  text-align: center;
}

.developer-icon {
  width: 80px;
  height: 80px;
  margin: 0 auto 20px;
  background: var(--accent-bg);
  border-radius: 20px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.developer-icon svg {
  width: 40px;
  height: 40px;
  color: var(--accent-color);
}

.developer-card h3 {
  font-size: 20px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 12px 0;
}

.developer-card p {
  font-size: 14px;
  color: var(--text-secondary);
  margin: 0 0 24px 0;
}

.developer-info {
  background: var(--bg-primary);
  border: 1px solid var(--border-color);
  border-radius: 12px;
  padding: 24px;
}

.developer-info h4 {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 16px 0;
}

.developer-info ul {
  list-style: none;
  padding: 0;
  margin: 0 0 20px 0;
}

.developer-info li {
  font-size: 14px;
  color: var(--text-secondary);
  padding-left: 24px;
  margin-bottom: 12px;
  position: relative;
}

.developer-info li::before {
  content: '✓';
  position: absolute;
  left: 0;
  color: var(--accent-color);
  font-weight: 600;
}

.doc-link {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  color: var(--accent-color);
  text-decoration: none;
}

.doc-link:hover {
  text-decoration: underline;
}

.doc-link svg {
  width: 18px;
  height: 18px;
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
