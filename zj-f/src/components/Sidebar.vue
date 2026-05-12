<template>
  <div>
    <aside class="sidebar">
	    <!-- 顶部 Logo 区域 -->
	    <div class="sidebar-header">
	      <button class="logo" @click="router.push('config')" :title="t('sidebar.openConfig')">
        <!-- 知枢官方Logo -->
        <svg class="logo-icon" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 15000 19486.07">
          <defs>
            <linearGradient id="logoGradSidebar" gradientUnits="userSpaceOnUse" x1="8909.13" y1="16457.5" x2="8909.18" y2="5625.57">
              <stop offset="0" style="stop-opacity:1; stop-color:#0A97F5"/>
              <stop offset="0.478431" style="stop-opacity:1; stop-color:#2DC7F9"/>
              <stop offset="1" style="stop-opacity:1; stop-color:white"/>
            </linearGradient>
          </defs>
          <path fill="#010101" d="M11114.3 16950.86l-55.03 -51.03 -155.5 -146.24c-389.27,-326.36 -137.88,-151.26 -703.11,390.92 -7.77,7.36 -13.12,17.48 -14.78,28.38l-52.32 389.87 -594.22 283.66 -720.38 326.65 -747.3 345.53 -855.78 387.3c-88.39,29.47 -295.9,-13.45 -742.87,-212.53 -41.29,-19.06 -73.71,-56.25 -73.39,-99.8 6.09,-847.2 24.71,-1303.78 -2.54,-1726.68l-301.34 -63.89c-269.75,-55.98 -467.54,-94.41 -593.44,-115.3 -1521.11,-250.96 -3042.89,-498.47 -4565.36,-742.47 -221.24,-35.36 -450.12,-72.05 -686.63,-110.1l327.46 -2544.82c61.83,-586.74 159.15,-1219.44 143.41,-1363.24l100.06 -810.38c7.77,-75.8 16.88,-151.99 27.3,-228.61 194.47,-1447.72 386.13,-2908.57 574.97,-4382.56 53.02,-413.42 142.22,-858.98 300.93,-1231.03 385.7,-903.45 1047.29,-1541.99 1984.75,-1915.65 439.95,-175.59 1025.34,-384.91 1530.37,-552.86 1867.18,-620.05 3590.37,-1196.07 5169.62,-1728 0.81,-0.31 1.7,-0.53 2.63,-0.64 6.81,-0.85 13.04,4.02 13.87,10.86 0.13,0.96 0.13,1.95 0.02,2.9 -24.67,260.7 -53.62,550.03 -86.83,867.96 -20.48,192.85 54.24,456.82 59.86,642.83 2.67,89.73 4.42,200.09 5.22,331.06 0.81,192.46 38.59,248.72 173.16,391.34 410.63,435.78 875.87,909.73 1395.77,1421.88 43.4,42.97 118.53,135.38 178.8,196.46 23.94,24.6 59.1,36.67 93.97,31.86 417.62,-61.15 919.05,-146.51 1504.3,-256.06 256.88,-47.96 470.21,-86.51 640.03,-115.7 367.22,-63.5 696.27,-143.85 1002.82,-208.93 1.01,-0.19 2.05,-0.35 3.08,-0.4 10.85,-0.56 20.13,7.94 20.71,19.03 0.06,1 0.03,2.04 -0.07,3.05 -37.25,364.83 -71.8,667.75 -103.67,908.83 -50.08,378.72 -121.2,674.3 -213.33,886.72 -233.3,536.25 -614.33,943.9 -1143.06,1223 -1.43,0.81 -2.65,1.62 -3.81,2.49 -11.71,9.16 -13.8,26.09 -4.64,37.81 0.91,1.16 1.92,2.24 3,3.25l919.9 862.44c13.55,12.62 23.19,29.4 27.23,47.64 2.2,11.36 -3.41,74.5 -16.79,189.42 -261.15,2240.56 -473.97,4035.83 -638.42,5385.79 -57.06,465.26 -151.87,846.13 -382.09,1263.57 -16.88,30.82 -85.57,133.8 -206.12,308.96 -288.47,419.45 -762.16,770.6 -1183.62,973.49 -310.44,149.2 -712.09,324.26 -1204.93,525.13 -12.34,5.04 -26.82,5.62 -40.35,1.35 -42.19,-14.56 -79.37,-42.74 -111.52,-84.53z"/>
          <path fill="#FEFFFC" d="M3269.23 12276.63l-2466.09 -405.41c-19.92,-3.23 -33.58,-22.03 -30.51,-42.12 20.87,-139.32 55.57,-396.34 104.05,-771.06 171.94,-1326.93 271.33,-2088.02 298.09,-2283.29 110.1,-802.48 215.64,-1615.67 316.61,-2439.56 9.64,-79.01 38.7,-225.41 87.18,-439.15 135.79,-599.18 408.89,-1129.25 819.21,-1590.22 630.41,-708.33 1477.35,-971.89 2337.55,-1278.45 114.09,-40.45 626.89,-213.21 1538.4,-518.28 337.21,-113.03 1692.8,-566.1 4066.76,-1359.22 1.24,-0.42 2.75,-0.77 4.27,-0.98 11.69,-1.41 22.33,7.07 23.8,18.95 0.17,1.45 0.2,2.88 0.1,4.35 -29.5,277.63 -64.33,557.46 -104.5,839.5 -49.28,344.46 -112.1,618.46 -188.42,822.03 -232.5,620.34 -643.93,1088.15 -1234.26,1403.41 -93.23,49.81 -224.6,106.47 -394.16,169.93 -926.49,347.14 -1865.04,640.42 -2579.39,887.93 -428.67,148.66 -856.97,283.64 -1182.81,565.29 -392.69,339.09 -634.81,752.67 -726.43,1240.7 -50.08,267.85 -97.48,579.35 -142.22,934.51 -186.42,1477.19 -360.66,2884.74 -522.71,4222.64 -0.02,0.43 -0.05,0.61 -0.07,0.79 -1.84,11.61 -12.77,19.56 -24.38,17.72 -0.1,-0.03 -0.2,-0.06 -0.28,-0.06l0.2 0.06z"/>
          <path fill="url(#logoGradSidebar)" d="M10518.06 13903.79l-451.99 3615.59c-2.09,17.62 -13.39,33.21 -29.83,40.83l-2806.71 1264.54c-2.45,1.06 -4.85,1.74 -7.34,2.09 -14.94,2.09 -28.72,-8.15 -30.78,-22.86 -0.36,-2.53 -0.36,-5.08 0.02,-7.6l675.73 -4960.87 167.13 -1316.63c0.13,-0.71 0.17,-1.18 0.2,-1.64 0.65,-12.42 -8.89,-23.01 -21.3,-23.67 -0.52,-0.02 -1.06,-0.02 -1.59,-0.02l-3486 0.02c-0.58,-0.02 -1.31,-0.05 -2.01,-0.1 -16.83,-1.18 -29.52,-15.77 -28.34,-32.57 0.05,-0.74 0.13,-1.47 0.23,-2.17l67.51 -421.56 423.45 -3061.11c59.2,-412.22 175.18,-788.96 347.94,-1130.22 269.99,-533.54 643.77,-989.7 1121.35,-1368.43 386.78,-293.84 820.43,-511.06 1300.96,-651.67 144.37,-47.67 279.91,-82.1 406.58,-103.26 1821.64,-302.95 2852.07,-475.16 3091.26,-516.7 476.76,-83.02 760.16,-132.43 850.15,-148.23 1416.13,-245.36 2175.88,-377.95 2279.27,-397.76 368.31,-70.71 687.3,-136.35 957.02,-196.88 0.81,-0.16 1.68,-0.26 2.57,-0.31 7.75,-0.25 14.26,5.8 14.53,13.58 0.02,0.91 -0.02,1.82 -0.17,2.73 -30.03,191.3 -57.64,425.28 -82.83,701.97 -25.97,283.91 -65.48,516 -118.5,696.29 -177.86,603.45 -543.21,1080.21 -1096.04,1430.31 -257.96,140.89 -520.58,249.63 -787.9,326.24 -170.08,40.46 -301.86,68.04 -395.34,82.78 -1222.47,192.32 -2445.06,382.74 -3667.79,571.32 -348.75,53.83 -638.83,150.65 -870.26,290.48 -201.16,121.61 -395.07,308.96 -581.75,562.07 -145.46,203.57 -249.25,424.15 -311.39,661.72 -0.1,0.38 -0.23,1.01 -0.32,1.64 -1.07,7.69 4.28,14.82 11.96,15.9 0.6,0.08 1.21,0.13 1.81,0.13l3557.52 0.02c0.28,-0.02 0.53,-0.02 0.81,0 7.29,0.39 12.93,6.44 12.54,13.51 0,0.3 -0.02,0.6 -0.07,0.9l-270.83 2151.17 -241.46 1918.45z"/>
          <path fill="#FEFFFC" d="M14845.99 8444.5c-198.49,1565.32 -397.38,3418.3 -575.36,4893.61 -70.31,581.77 -108.06,1066.72 -290.48,1524.74 -286.04,718.78 -939.74,1351.17 -1646.08,1659.74 -384.88,168.2 -726.27,316.45 -1024.12,444.75 -1.56,0.66 -3.55,1.24 -5.6,1.56 -13.12,2.09 -25.49,-6.89 -27.55,-20.03 -0.33,-2.03 -0.39,-4.12 -0.18,-6.16 41.52,-330.71 168.22,-1316.75 380.07,-2958.13 208.4,-1613.27 347.82,-2725.39 418.25,-3336.36 39.92,-347.38 86.54,-756.65 139.83,-1227.82 4.14,-33.54 26.12,-60.65 56.79,-71.16l2547.52 -926.04c1.42,-0.53 2.98,-0.91 4.55,-1.12 10.99,-1.37 21.02,6.49 22.37,17.49 0.2,1.58 0.2,3.23 0,4.81l0 0.1z"/>
          <path fill="#FEFFFC" d="M6714.05 14199.12c7.9,1.09 13.55,8.39 12.52,16.23l-351.6 2561.15c-0.08,0.56 -0.13,0.84 -0.17,1.12 -2.81,14.36 -16.56,23.8 -30.72,21.04 -0.25,-0.05 -0.53,-0.13 -0.79,-0.17 -279.68,-60.71 -528.93,-109.44 -747.77,-146.13 -1498.21,-250.72 -2245.91,-379.67 -3498.26,-574.94 -330.79,-51.7 -807.96,-132.06 -1431.52,-241.07 -47.14,-8.02 -155.48,-19.28 -325.03,-33.74 0.05,-0.02 -0.31,-0.05 -0.6,-0.1 -24.48,-2.57 -42.27,-24.32 -39.72,-48.61 0.02,-0.4 0.07,-0.81 0.13,-1.21l343.96 -2506.2c0.09,-0.58 0.19,-1.18 0.35,-1.76 2.52,-10.12 12.77,-16.27 22.89,-13.75 0.68,0.17 1.37,0.4 2.04,0.63 79.05,30.28 180.95,54.68 305.78,73.15 559.27,82.78 1666.54,280.85 2509.88,399.78 475.15,66.95 752.79,107.41 832.89,121.34 877.45,152.27 1468.46,219.78 2395.76,373.25z"/>
        </svg>
        <span class="logo-text">知枢</span>
      </button>
	      <button @click="$emit('toggle-sidebar')" class="toggle-sidebar-btn" :title="t('sidebar.collapseSidebar')">
        <svg viewBox="0 0 24 24" fill="none">
          <path d="M4 6h16M4 12h16M4 18h16" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
        </svg>
      </button>
    </div>

    <!-- 导航菜单 -->
    <nav class="nav-menu" v-show="false">
      <button
        v-for="route in mainMenuRoutes"
        :key="route.path"
        class="nav-item"
        :class="{ active: isCurrentRoute(route.path) }"
        @click="navigateTo(route.path)"
      >
        <svg class="nav-icon" viewBox="0 0 24 24" fill="none">
          <path v-for="(path, i) in getIconPaths(route.icon)" :key="i" :d="path" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
	        <span>{{ t(route.labelKey || route.name) }}</span>
      </button>
    </nav>

    <!-- 新对话按钮 (仅在对对话页面显示) -->
    <div class="new-chat-section" v-show="isCurrentRoute('chat')">
      <button @click="$emit('new-chat')" class="new-chat-btn-large">
        <svg viewBox="0 0 24 24" fill="none">
          <path d="M12 5v14m-7-7h14" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
        </svg>
        <span>{{ t('sidebar.newChat') }}</span>
      </button>
    </div>

    <!-- 对话列表 -->
    <div class="conversations-list">
      <div v-if="conversations.length === 0" class="empty-state">
        <p>{{ t('sidebar.noConversations') }}</p>
      </div>
      <div 
        v-for="conv in conversations" 
        :key="conv.id"
        class="conversation-item"
        :class="{ active: conv.id === currentConversationId }"
      >
        <div class="conversation-main" @click="$emit('select-conversation', conv.id)">
          <div class="conversation-content">
            <div class="conversation-title">{{ conv.title }}</div>
	            <div class="conversation-preview">{{ conv.lastMessage || t('sidebar.startNewChat') }}</div>
          </div>
          <div class="conversation-time">{{ formatTime(conv.time) }}</div>
        </div>
	        <button 
	          @click.stop="handleDelete(conv.id)" 
	          class="delete-btn"
	          :title="t('sidebar.deleteConversation')"
	        >
          <svg viewBox="0 0 24 24" fill="none">
            <path d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
          </svg>
        </button>
      </div>
    </div>

	    <!-- 底部用户中心 -->
	    <div class="sidebar-footer">
	      <div class="user-profile" @click="toggleUserMenu">
	        <div class="user-avatar">
	          <svg viewBox="0 0 24 24" fill="none">
            <circle cx="12" cy="12" r="10" fill="var(--user-message-bg)"/>
            <circle cx="12" cy="9" r="3" fill="var(--accent-color)"/>
            <path d="M6 19c0-3 2.5-5 6-5s6 2 6 5" stroke="var(--accent-color)" stroke-width="2" stroke-linecap="round" fill="none"/>
          </svg>
        </div>
        <div class="user-info">
          <div class="user-name">{{ userName }}</div>
        </div>
        <svg class="expand-icon" viewBox="0 0 24 24" fill="none">
          <path d="M6 9l6 6 6-6" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
        </svg>
      </div>

      <!-- 用户菜单弹窗 -->
      <transition name="menu-fade">
        <div v-if="showUserMenu" class="user-menu">
          <div class="menu-item" @click="handleSettings">
            <svg viewBox="0 0 24 24" fill="none">
              <path d="M12 15a3 3 0 100-6 3 3 0 000 6z" stroke="currentColor" stroke-width="2"/>
              <path d="M19.4 15a1.65 1.65 0 00.33 1.82l.06.06a2 2 0 010 2.83 2 2 0 01-2.83 0l-.06-.06a1.65 1.65 0 00-1.82-.33 1.65 1.65 0 00-1 1.51V21a2 2 0 01-4 0v-.09A1.65 1.65 0 009 19.4a1.65 1.65 0 00-1.82.33l-.06.06a2 2 0 01-2.83 0 2 2 0 010-2.83l.06-.06a1.65 1.65 0 00.33-1.82 1.65 1.65 0 00-1.51-1H3a2 2 0 010-4h.09A1.65 1.65 0 004.6 9a1.65 1.65 0 00-.33-1.82l-.06-.06a2 2 0 010-2.83 2 2 0 012.83 0l.06.06a1.65 1.65 0 001.82.33H9a1.65 1.65 0 001-1.51V3a2 2 0 014 0v.09a1.65 1.65 0 001 1.51 1.65 1.65 0 001.82-.33l.06-.06a2 2 0 012.83 0 2 2 0 010 2.83l-.06.06a1.65 1.65 0 00-.33 1.82V9a1.65 1.65 0 001.51 1H21a2 2 0 010 4h-.09a1.65 1.65 0 00-1.51 1z" stroke="currentColor" stroke-width="2"/>
            </svg>
            <span>{{ t('sidebar.settings') }}</span>
          </div>
          <div class="menu-divider"></div>
          <div class="menu-item logout-item" @click="handleLogout">
            <svg viewBox="0 0 24 24" fill="none">
              <path d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            </svg>
            <span>{{ t('sidebar.logout') }}</span>
          </div>
        </div>
      </transition>
    </div>
  </aside>

  <!-- 设置窗口 -->
  <SettingsModal 
    v-if="showSettings" 
    :currentUser="currentUser"
    @close="showSettings = false"
    @theme-change="handleThemeChange"
  />
  </div>
</template>

<script setup>
import { ref, watch, onMounted, onUnmounted, computed } from 'vue'
import SettingsModal from './SettingsModal.vue'
import { useLanguage } from '../composables/useLanguage'
import router, { routerState } from '../router'
import { iconPaths } from '../composables/useIcons'

const { t } = useLanguage()

// 获取主导航菜单
const mainMenuRoutes = computed(() => router.getMainMenuRoutes())

// 检查当前路由
const isCurrentRoute = (path) => {
  return routerState.currentRoute === path
}

// 路由导航
const navigateTo = (path) => {
  router.push(path)
}

// 获取图标路径
const getIconPaths = (iconName) => {
  return iconPaths[iconName]?.paths || iconPaths.chat.paths
}

const props = defineProps({
  conversations: Array,
  currentConversationId: [Number, String],
  currentUser: Object
})

const emit = defineEmits(['new-chat', 'select-conversation', 'delete-conversation', 'toggle-sidebar', 'logout'])

const userName = ref('用户')
const showUserMenu = ref(false)
const showSettings = ref(false)

// 监听对话列表变化
watch(() => props.conversations, (newConv) => {
  console.log('👀 Sidebar - 对话列表已更新:', newConv)
  console.log('👀 Sidebar - 对话数量:', newConv?.length || 0)
}, { immediate: true, deep: true })

// 监听用户信息变化
watch(() => props.currentUser, (user) => {
  if (user) {
    userName.value = user.username || user.first_name || '用户'
  }
}, { immediate: true })

const handleDelete = (id) => {
  if (confirm(t('sidebar.deleteConversationConfirm'))) {
    emit('delete-conversation', id)
  }
}

const toggleUserMenu = () => {
  showUserMenu.value = !showUserMenu.value
}

const handleSettings = () => {
  showUserMenu.value = false
  showSettings.value = true
}

const handleThemeChange = (theme) => {
  console.log('主题切换:', theme)
  // 这里可以实现主题切换逻辑
}

const handleLogout = () => {
  showUserMenu.value = false
  if (confirm(t('sidebar.logoutConfirm'))) {
    emit('logout')
  }
}

const formatTime = (date) => {
  if (!date) return ''
  const now = new Date()
  const diff = now - new Date(date)
  const minutes = Math.floor(diff / 60000)
  const hours = Math.floor(diff / 3600000)
  const days = Math.floor(diff / 86400000)
  
  if (minutes < 1) return t('time.justNow')
  if (minutes < 60) return t('time.minutesAgo', { count: minutes })
  if (hours < 24) return t('time.hoursAgo', { count: hours })
  if (days < 7) return t('time.daysAgo', { count: days })
  return new Date(date).toLocaleDateString()
}

// 点击外部关闭菜单
const handleClickOutside = (e) => {
  if (showUserMenu.value && !e.target.closest('.sidebar-footer')) {
    showUserMenu.value = false
  }
}

onMounted(() => {
  document.addEventListener('click', handleClickOutside)
})

onUnmounted(() => {
  document.removeEventListener('click', handleClickOutside)
})
</script>

<style scoped>
.sidebar {
  width: 280px;
  background: var(--bg-primary);
  border-right: 1px solid var(--border-color);
  display: flex;
  flex-direction: column;
  height: 100vh;
  transition: background-color 0.3s ease;
}

.sidebar-header {
  padding: 16px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-bottom: 1px solid var(--border-color);
}

.logo {
  display: flex;
  align-items: center;
  gap: 0;
  padding: 8px 12px;
  background: none;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
  font-family: inherit;
}

.logo:hover {
  background: var(--hover-bg);
}

.logo-icon {
  width: 30px;
  height: 36px;
  transition: all 0.2s;
}

.logo:hover .logo-icon {
  transform: scale(1.02);
}

.logo-text {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
}

.toggle-sidebar-btn {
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

.toggle-sidebar-btn:hover {
  background: var(--hover-bg);
  color: var(--text-primary);
}

.toggle-sidebar-btn svg {
  width: 18px;
  height: 18px;
}

/* 导航菜单 */
.nav-menu {
  padding: 12px 12px 0 12px;
  display: flex;
  flex-direction: column;
  gap: 4px;
  border-bottom: 1px solid var(--border-color);
}

.nav-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px 12px;
  background: none;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
  color: var(--text-secondary);
  font-size: 14px;
  font-weight: 500;
  text-align: left;
  font-family: inherit;
  width: 100%;
}

.nav-item:hover {
  background: var(--hover-bg);
  color: var(--accent-color);
}

.nav-item.active {
  background: var(--accent-bg);
  color: var(--accent-color);
}

.nav-icon {
  width: 20px;
  height: 20px;
  flex-shrink: 0;
}

.new-chat-section {
  padding: 12px;
}

.new-chat-btn-large {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 12px 16px;
  background: var(--accent-bg);
  border: none;
  border-radius: 8px;
  font-size: 15px;
  font-weight: 500;
  color: var(--accent-color);
  cursor: pointer;
  transition: all 0.2s;
}

.new-chat-btn-large:hover {
  background: var(--accent-color);
  color: white;
}

.new-chat-btn-large svg {
  width: 18px;
  height: 18px;
}

.conversations-list {
  flex: 1;
  overflow-y: auto;
  padding: 8px;
}

.empty-state {
  padding: 40px 20px;
  text-align: center;
  color: var(--text-tertiary);
  font-size: 15px;
}

.conversation-item {
  border-radius: 8px;
  margin-bottom: 4px;
  transition: all 0.2s;
  display: flex;
  align-items: center;
  position: relative;
  overflow: hidden;
}

.conversation-item:hover {
  background: var(--hover-bg);
}

.conversation-item.active {
  background: var(--accent-bg);
}

.conversation-main {
  flex: 1;
  padding: 12px;
  cursor: pointer;
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  min-width: 0;
}

.conversation-content {
  flex: 1;
  min-width: 0;
}

.delete-btn {
  width: 32px;
  height: 32px;
  border: none;
  background: transparent;
  color: var(--text-tertiary);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0;
  transition: all 0.2s;
  flex-shrink: 0;
  margin-right: 8px;
}

.conversation-item:hover .delete-btn {
  opacity: 1;
}

.delete-btn:hover {
  color: var(--danger-color);
  background: rgba(244, 67, 54, 0.1);
  border-radius: 6px;
}

.delete-btn svg {
  width: 18px;
  height: 18px;
}

.conversation-title {
  font-size: 15px;
  font-weight: 500;
  color: var(--text-primary);
  margin-bottom: 4px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.conversation-preview {
  font-size: 13px;
  color: var(--text-tertiary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.conversation-time {
  font-size: 12px;
  color: var(--text-tertiary);
  flex-shrink: 0;
  margin-left: 8px;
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

.sidebar-footer {
  padding: 16px 12px;
  position: relative;
  flex-shrink: 0;
  border-top: 1px solid var(--border-color);
  margin-top: auto;
}

.user-profile {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px 8px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
}

.user-profile:hover {
  background: var(--hover-bg);
}

.user-avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: var(--bg-secondary);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  overflow: hidden;
}

.user-avatar svg {
  width: 36px;
  height: 36px;
}

.user-info {
  flex: 1;
  min-width: 0;
}

.user-name {
  font-size: 14px;
  font-weight: 500;
  color: var(--text-primary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.expand-icon {
  width: 16px;
  height: 16px;
  color: var(--text-tertiary);
  flex-shrink: 0;
}

.user-menu {
  position: absolute;
  bottom: 100%;
  left: 12px;
  right: 12px;
  background: var(--bg-primary);
  border-radius: 8px;
  box-shadow: 0 4px 16px var(--shadow);
  padding: 8px;
  margin-bottom: 8px;
  z-index: 100;
}

.menu-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px 12px;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.2s;
  font-size: 14px;
  color: var(--text-primary);
}

.menu-item:hover {
  background: var(--hover-bg);
}

.menu-item svg {
  width: 18px;
  height: 18px;
  color: var(--text-secondary);
}

.menu-divider {
  height: 1px;
  background: var(--border-color);
  margin: 4px 0;
}

.menu-fade-enter-active,
.menu-fade-leave-active {
  transition: all 0.2s;
}

.menu-fade-enter-from,
.menu-fade-leave-to {
  opacity: 0;
  transform: translateY(10px);
}

.logout-item {
  color: var(--danger-color);
}

.logout-item:hover {
  background: rgba(244, 67, 54, 0.1);
}

.logout-item svg {
  color: var(--danger-color);
}
</style>
