import { reactive, watch } from 'vue'

/**
 * 路由配置
 */
export const routes = {
  // 主界面 - 对话
  chat: {
    path: 'chat',
    name: '对话',
    labelKey: 'nav.chat',
    icon: 'chat',
    component: 'ChatInterface'
  },
  // 智能体工作台
  workbench: {
    path: 'workbench',
    name: '工作台',
    labelKey: 'nav.workbench',
    icon: 'workbench',
    component: 'AgentWorkbench'
  },
  // 智能体构建器
  agentBuilder: {
    path: 'agent-builder',
    name: '智能体构建',
    labelKey: 'nav.agentBuilder',
    icon: 'agent',
    component: 'AgentBuilder'
  },
  // 工作流编辑器
  workflow: {
    path: 'workflow',
    name: '工作流',
    labelKey: 'nav.workflow',
    icon: 'workflow',
    component: 'WorkflowEditor'
  },
  // 应用插件管理
  plugins: {
    path: 'plugins',
    name: '插件管理',
    labelKey: 'nav.plugins',
    icon: 'plugin',
    component: 'PluginManagement'
  },
  // 知识库管理
  knowledge: {
    path: 'knowledge',
    name: '知识库',
    labelKey: 'nav.knowledge',
    icon: 'knowledge',
    component: 'KnowledgeBase'
  },
  // 配置页面
  config: {
    path: 'config',
    name: '配置',
    labelKey: 'nav.config',
    icon: 'config',
    component: 'ConfigPage'
  }
}

/**
 * 路由状态管理
 */
const routerState = reactive({
  currentRoute: 'chat',
  previousRoute: null,
  routeParams: {},
  routeHistory: []
})

/**
 * Router 类
 */
class Router {
  constructor() {
    // 监听路由变化，自动同步到 URL hash
    watch(() => routerState.currentRoute, (newRoute) => {
      if (typeof window !== 'undefined') {
        const hash = `#${newRoute}`
        if (window.location.hash !== hash) {
          window.location.hash = hash
        }
      }
    })

    // 监听浏览器 hash 变化
    if (typeof window !== 'undefined') {
      window.addEventListener('hashchange', this.handleHashChange)
      // 初始化时从 hash 读取路由
      this.initFromHash()
    }
  }

  /**
   * 从 URL hash 初始化路由
   */
  initFromHash() {
    const hash = window.location.hash.slice(1) // 移除 #
    if (hash && routes[hash]) {
      routerState.currentRoute = hash
    }
  }

  /**
   * 处理 hash 变化
   */
  handleHashChange = () => {
    const hash = window.location.hash.slice(1)
    if (hash && routes[hash]) {
      this.push(hash, { skipHistory: true })
    }
  }

  /**
   * 导航到指定路由
   */
  push(route, params = {}) {
    if (!routes[route]) {
      console.warn(`路由 "${route}" 不存在`)
      return
    }

    // 记录历史（如果不是从 hash 触发的）
    if (!params.skipHistory) {
      routerState.previousRoute = routerState.currentRoute
      routerState.routeHistory.push(routerState.currentRoute)
    }

    routerState.currentRoute = route
    routerState.routeParams = { ...routerState.routeParams, ...params }

    // 清理临时参数
    delete routerState.routeParams.skipHistory
  }

  /**
   * 返回上一页
   */
  back() {
    if (routerState.routeHistory.length > 0) {
      const previous = routerState.routeHistory.pop()
      routerState.currentRoute = previous
      routerState.previousRoute = null
    } else if (routerState.previousRoute) {
      routerState.currentRoute = routerState.previousRoute
      routerState.previousRoute = null
    } else {
      // 如果没有历史记录，返回到聊天页面
      routerState.currentRoute = 'chat'
    }
  }

  /**
   * 替换当前路由
   */
  replace(route, params = {}) {
    this.push(route, { ...params, replace: true })
  }

  /**
   * 获取当前路由
   */
  get currentRoute() {
    return routerState.currentRoute
  }

  /**
   * 获取当前路由配置
   */
  get currentRouteConfig() {
    return routes[routerState.currentRoute] || routes.chat
  }

  /**
   * 获取路由参数
   */
  get params() {
    return routerState.routeParams
  }

  /**
   * 检查是否在指定路由
   */
  is(route) {
    return routerState.currentRoute === route
  }

  /**
   * 获取所有路由配置
   */
  getRoutes() {
    return routes
  }

  /**
   * 获取主导航菜单（空，所有功能都在知枢中）
   */
  getMainMenuRoutes() {
    return []
  }
}

// 创建单例实例
const router = new Router()

// 导出路由状态和实例
export { routerState }
export default router
