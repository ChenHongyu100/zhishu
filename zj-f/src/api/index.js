import axios from 'axios'

const DEFAULT_API_BASE_URL = '/api'
const API_BASE_URL = (import.meta?.env?.VITE_API_BASE_URL || DEFAULT_API_BASE_URL).replace(/\/+$/, '')

const unwrapApiPayload = (data) => {
  if (!data || typeof data !== 'object') return data
  return data.data ?? data.result ?? data.payload ?? data
}

const getTokenPairFromResponse = (data) => {
  if (!data || typeof data !== 'object') return { access: undefined, refresh: undefined }
  const unwrapped = unwrapApiPayload(data)
  const access =
    unwrapped?.access ??
    unwrapped?.access_token ??
    unwrapped?.accessToken ??
    unwrapped?.token ??
    unwrapped?.jwt ??
    unwrapped?.tokens?.access ??
    data?.tokens?.access ??
    data?.data?.access ??
    data?.data?.tokens?.access
  const refresh =
    unwrapped?.refresh ??
    unwrapped?.refresh_token ??
    unwrapped?.refreshToken ??
    unwrapped?.tokens?.refresh ??
    data?.tokens?.refresh ??
    data?.data?.refresh ??
    data?.data?.tokens?.refresh
  return { access, refresh }
}

// 创建 axios 实例
const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// 用于 token 刷新（不走 api 实例，避免拦截器递归）
const refreshApi = axios.create({
  baseURL: API_BASE_URL,
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// 请求拦截器 - 添加 JWT token
api.interceptors.request.use(
  config => {
    const token = sessionStorage.getItem('access_token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
    return config
  },
  error => {
    return Promise.reject(error)
  }
)

// 响应拦截器 - 处理 token 过期
api.interceptors.response.use(
  response => {
    // 如果是blob类型（文件下载），返回完整response
    if (response.config.responseType === 'blob') {
      return response
    }
    return response.data
  },
  async error => {
    const originalRequest = error.config
    
    // 如果是 401 错误且不是刷新 token 请求，尝试刷新 token
    if (error.response?.status === 401 && !originalRequest._retry && !originalRequest.url.includes('/auth/')) {
      originalRequest._retry = true
      
      try {
        const refreshToken = sessionStorage.getItem('refresh_token')
        if (refreshToken) {
          const response = await refreshApi.post('/auth/token/refresh/', {
            refresh: refreshToken
          })
          
          const { access, refresh } = getTokenPairFromResponse(response.data)
          if (!access) {
            throw new Error('刷新 token 失败：响应缺少 access token')
          }
          sessionStorage.setItem('access_token', access)
          if (refresh) {
            sessionStorage.setItem('refresh_token', refresh)
          }
          
          // 重试原请求
          originalRequest.headers.Authorization = `Bearer ${access}`
          return api(originalRequest)
        }
      } catch (refreshError) {
        // 刷新失败，清除 token 并跳转到登录页
        sessionStorage.removeItem('access_token')
        sessionStorage.removeItem('refresh_token')
        sessionStorage.removeItem('user')
        window.location.hash = '#/login'
        return Promise.reject(refreshError)
      }
    }
    
    const message = error.response?.data?.error || error.message || '请求失败'
    console.error('API Error:', message)
    return Promise.reject(error)
  }
)

// ==================== 知识库 API ====================

/**
 * 获取所有知识库
 */
export const getKnowledgeBases = (config = {}) => {
  return api.get('/knowledge-bases/', config)
}

/**
 * 创建知识库
 */
export const createKnowledgeBase = (data) => {
  return api.post('/knowledge-bases/', data)
}

/**
 * 删除知识库
 */
export const deleteKnowledgeBase = (id) => {
  return api.delete(`/knowledge-bases/${id}/`)
}

/**
 * 获取知识库详情
 */
export const getKnowledgeBase = (id) => {
  return api.get(`/knowledge-bases/${id}/`)
}



/**
 * 更新知识库
 */
export const updateKnowledgeBase = (id, data) => {
  return api.put(`/knowledge-bases/${id}/`, data)
}

/**
 * 上传文档到知识库
 */
export const uploadDocumentToKB = (kbId, file) => {
  const formData = new FormData()
  formData.append('file', file)
  
  return api.post(`/knowledge-bases/${kbId}/upload_document/`, formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    },
    timeout: 300000  // 5分钟超时，用于大文件上传和向量化处理
  })
}

/**
 * 获取知识库的文档列表
 */
export const getKBDocuments = (kbId, config = {}) => {
  return api.get(`/knowledge-bases/${kbId}/documents/`, config)
}

/**
 * 在知识库中搜索
 */
export const searchInKB = (kbId, query, useVector = true, topK = 5, useHybrid = true) => {
  return api.post(`/knowledge-bases/${kbId}/search/`, {
    query,
    use_vector: useVector,
    use_hybrid: useHybrid,
    top_k: topK
  })
}

/**
 * 知识库 RAG 查询
 */
export const ragQueryKB = (kbId, query, topK = 3) => {
  return api.post(`/knowledge-bases/${kbId}/rag_query/`, {
    query,
    top_k: topK
  })
}

// ==================== 文档 API ====================

/**
 * 获取文档详情
 */
export const getDocument = (id) => {
  return api.get(`/documents/${id}/`)
}

/**
 * 删除文档
 */
export const deleteDocument = (id) => {
  return api.delete(`/documents/${id}/`)
}

/**
 * 下载文档
 */
export const downloadDocument = (id) => {
  return api.get(`/documents/${id}/download/`, {
    responseType: 'blob',
    timeout: 60000
  })
}

// ==================== 向量数据库 API ====================

/**
 * 向量搜索
 */
export const vectorSearch = (collectionName, query, topK = 5) => {
  return api.post('/vector/search/', {
    collection_name: collectionName,
    query,
    top_k: topK
  })
}

/**
 * RAG 查询
 */
export const ragQuery = (collectionName, query, topK = 3, useLLM = true) => {
  return api.post('/vector/rag/', {
    collection_name: collectionName,
    query,
    top_k: topK,
    use_llm: useLLM
  })
}

/**
 * 获取所有向量集合
 */
export const getVectorCollections = () => {
  return api.get('/vector/collections/')
}

/**
 * 创建向量集合
 */
export const createVectorCollection = (name) => {
  return api.post('/vector/collections/', { name })
}

/**
 * 删除向量集合
 */
export const deleteVectorCollection = (name) => {
  return api.delete('/vector/collections/', { data: { name } })
}

/**
 * 添加文档到向量数据库
 */
export const addVectorDocument = (collectionName, file) => {
  const formData = new FormData()
  formData.append('file', file)
  formData.append('collection_name', collectionName)
  
  return api.post('/vector/documents/', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    },
    timeout: 300000  // 5分钟超时，用于大文件上传和向量化处理
  })
}

/**
 * 从向量数据库删除文档
 */
export const deleteVectorDocument = (collectionName, documentId) => {
  return api.delete('/vector/documents/', {
    data: {
      collection_name: collectionName,
      document_id: documentId
    }
  })
}

// ==================== 聊天 API ====================

/**
 * 发送聊天消息
 */
export const sendChatMessage = (message, hasFile = false, model = 'zhipu') => {
  return api.post('/chat/', {
    message,
    hasFile,
    model
  })
}

/**
 * LLM 统一聊天接口
 */
export const llmChat = (messages, model = 'zhipu', temperature = 0.7, maxTokens = 2000) => {
  return api.post('/llm/chat/', {
    messages,
    model,
    temperature,
    max_tokens: maxTokens
  })
}

// ==================== 文档处理 API ====================

/**
 * 处理文档
 */
export const processDocument = (file) => {
  const formData = new FormData()
  formData.append('file', file)
  
  return api.post('/process/', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    },
    timeout: 120000  // 2分钟超时，用于文档处理
  })
}

/**
 * AI 分析文档
 */
export const analyzeDocument = (file) => {
  const formData = new FormData()
  formData.append('file', file)
  
  return api.post('/analyze/', formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    },
    timeout: 120000  // 2分钟超时，用于AI分析
  })
}

// ==================== 模型配置 API ====================

/**
 * 获取所有模型配置
 */
export const getModelConfigs = () => {
  return api.get('/model-configs/')
}

/**
 * 获取当前激活的模型配置
 */
export const getActiveModelConfig = () => {
  return api.get('/model-configs/active/')
}

/**
 * 创建模型配置
 */
export const createModelConfig = (data) => {
  return api.post('/model-configs/', data)
}

/**
 * 激活模型配置
 */
export const activateModelConfig = (id) => {
  return api.post(`/model-configs/${id}/activate/`)
}

/**
 * 停用模型配置
 */
export const deactivateModelConfig = (id) => {
  return api.post(`/model-configs/${id}/deactivate/`)
}

/**
 * 删除模型配置
 */
export const deleteModelConfig = (id) => {
  return api.delete(`/model-configs/${id}/`)
}

/**
 * 获取预设模型配置
 */
export const getModelPresets = () => {
  return api.get('/model-configs/presets/')
}

export default api


// ==================== 认证 API ====================

/**
 * 用户注册
 */
export const register = (data) => {
  return api.post('/auth/register/', data)
}

/**
 * 用户登录
 */
export const login = async (username, password) => {
  try {
    const data = await api.post('/auth/login/', { username, password }, {
      timeout: 10000
    })
    const payload = unwrapApiPayload(data)
    const { access, refresh } = getTokenPairFromResponse(payload)
    const user = payload?.user ?? payload?.profile ?? data?.user ?? data?.profile ?? data?.data?.user
    return {
      ...payload,
      access,
      refresh,
      user
    }
  } catch (error) {
    console.error('Login API error:', error)
    if (error.code === 'ECONNABORTED' || error.message.includes('timeout')) {
      throw new Error('登录请求超时，请检查网络连接或后端服务状态')
    }
    throw error
  }
}

/**
 * 用户登出
 */
export const logout = () => {
  const refreshToken = sessionStorage.getItem('refresh_token')
  return api.post('/auth/logout/', { refresh: refreshToken })
}

/**
 * 获取当前用户信息
 */
export const getUserInfo = () => {
  return api.get('/auth/user/')
}

/**
 * 刷新 token
 */
export const refreshToken = (refresh) => {
  return api.post('/auth/token/refresh/', { refresh })
}

// ==================== 超级管理员 API ====================

/**
 * 获取所有用户（仅超级管理员）
 */
export const getAdminUsers = () => {
  return api.get('/admin/users/')
}

/**
 * 赋予用户管理员权限（仅超级管理员）
 */
export const grantAdminRole = (userId) => {
  return api.post('/admin/users/grant-admin/', { user_id: userId })
}

/**
 * 设置用户管理员/超级管理员权限（仅超级管理员）
 */
export const setUserRoles = (userId, roles) => {
  return api.post('/admin/users/set-roles/', { user_id: userId, ...roles })
}

// ==================== 模型目录（超级管理员全局开关） ====================

/**
 * 获取可见模型列表（所有登录用户可用，仅返回展出的模型）
 */
export const getVisibleModels = () => {
  return api.get('/models/')
}

/**
 * 获取模型目录（仅超级管理员，包含隐藏模型）
 */
export const getAdminModelCatalog = () => {
  return api.get('/admin/models/')
}

/**
 * 设置模型是否展出（仅超级管理员）
 */
export const setAdminModelVisibility = (modelId, isVisible) => {
  return api.post('/admin/models/set-visibility/', { model_id: modelId, is_visible: isVisible })
}

// ==================== 用户模型分配 API ====================

/**
 * 获取用户的模型分配列表（超级管理员）
 */
export const getAdminUserModelAllocations = (userId) => {
  return api.get(`/admin/users/model-allocations/?user_id=${userId}`)
}

/**
 * 给用户分配模型（超级管理员）
 */
export const adminAssignModelToUser = (userId, modelId) => {
  return api.post('/admin/users/assign-model/', { user_id: userId, model_id: modelId })
}

/**
 * 移除用户的模型分配（超级管理员）
 */
export const adminRevokeModelFromUser = (userId, modelId) => {
  return api.post('/admin/users/revoke-model/', { user_id: userId, model_id: modelId })
}

/**
 * 批量设置用户的模型分配（超级管理员）
 */
export const adminSetUserModels = (userId, modelIds) => {
  return api.post('/admin/users/set-models/', { user_id: userId, model_ids: modelIds })
}

// ==================== 用户用量统计和知识库 API ====================

/**
 * 获取指定用户的 Token 使用统计（超级管理员）
 */
export const getAdminUserTokenUsage = (userId, days = 30) => {
  return api.get(`/admin/users/token-usage/?user_id=${userId}&days=${days}`)
}

/**
 * 获取知识库列表（超级管理员）
 */
export const getAdminUserKnowledgeBases = () => {
  return api.get('/admin/users/knowledge-bases/')
}

/**
 * 获取当前用户可用的模型列表
 */
export const getUserAvailableModels = () => {
  return api.get('/models/available/')
}

// ==================== 智能体 API ====================

/**
 * 获取所有智能体
 */
export const getAgents = () => {
  return api.get('/agents/')
}

/**
 * 获取智能体详情
 */
export const getAgent = (id) => {
  return api.get(`/agents/${id}/`)
}

/**
 * 创建智能体
 */
export const createAgent = (data) => {
  return api.post('/agents/', data)
}

/**
 * 更新智能体
 */
export const updateAgent = (id, data) => {
  return api.put(`/agents/${id}/`, data)
}

/**
 * 删除智能体
 */
export const deleteAgent = (id) => {
  return api.delete(`/agents/${id}/`)
}

/**
 * 执行智能体
 */
export const executeAgent = (id, inputText, context = {}) => {
  return api.post(`/agents/${id}/execute/`, {
    input_text: inputText,
    context
  })
}

/**
 * 获取预设智能体
 */
export const getAgentPresets = () => {
  return api.get('/agents/presets/')
}

/**
 * 获取智能体统计数据
 */
export const getAgentStatistics = () => {
  return api.get('/agents/statistics/')
}

// ==================== 工作流 API ====================

/**
 * 获取所有工作流
 */
export const getWorkflows = () => {
  return api.get('/workflows/')
}

/**
 * 获取工作流详情
 */
export const getWorkflow = (id) => {
  return api.get(`/workflows/${id}/`)
}

/**
 * 创建工作流
 */
export const createWorkflow = (data) => {
  return api.post('/workflows/', data)
}

/**
 * 更新工作流
 */
export const updateWorkflow = (id, data) => {
  return api.put(`/workflows/${id}/`, data)
}

/**
 * 删除工作流
 */
export const deleteWorkflow = (id) => {
  return api.delete(`/workflows/${id}/`)
}

/**
 * 执行工作流
 */
export const executeWorkflow = (id, input = {}) => {
  return api.post(`/workflows/${id}/execute/`, { input })
}

// ==================== 插件 API ====================

/**
 * 获取所有插件
 */
export const getPlugins = () => {
  return api.get('/plugins/')
}

/**
 * 获取插件详情
 */
export const getPlugin = (id) => {
  return api.get(`/plugins/${id}/`)
}

/**
 * 创建插件
 */
export const createPlugin = (data) => {
  return api.post('/plugins/', data)
}

/**
 * 更新插件
 */
export const updatePlugin = (id, data) => {
  return api.put(`/plugins/${id}/`, data)
}

/**
 * 删除插件
 */
export const deletePlugin = (id) => {
  return api.delete(`/plugins/${id}/`)
}

/**
 * 安装插件
 */
export const installPlugin = (id) => {
  return api.post(`/plugins/${id}/install/`)
}

/**
 * 卸载插件
 */
export const uninstallPlugin = (id) => {
  return api.post(`/plugins/${id}/uninstall/`)
}

/**
 * 启用插件
 */
export const enablePlugin = (id) => {
  return api.post(`/plugins/${id}/enable/`)
}

/**
 * 禁用插件
 */
export const disablePlugin = (id) => {
  return api.post(`/plugins/${id}/disable/`)
}

/**
 * 获取已安装的插件列表
 */
export const getInstalledPlugins = () => {
  return api.get('/plugins/installed/')
}

/**
 * 获取插件市场列表
 */
export const getPluginMarketplace = () => {
  return api.get('/plugins/marketplace/')
}

// ==================== 智能体模板 API ====================

/**
 * 获取所有智能体模板
 */
export const getAgentTemplates = () => {
  return api.get('/templates/')
}

/**
 * 获取智能体模板详情
 */
export const getAgentTemplate = (id) => {
  return api.get(`/templates/${id}/`)
}

/**
 * 创建智能体模板
 */
export const createAgentTemplate = (data) => {
  return api.post('/templates/', data)
}

/**
 * 更新智能体模板
 */
export const updateAgentTemplate = (id, data) => {
  return api.put(`/templates/${id}/`, data)
}

/**
 * 删除智能体模板
 */
export const deleteAgentTemplate = (id) => {
  return api.delete(`/templates/${id}/`)
}

/**
 * 使用模板创建智能体
 */
export const useAgentTemplate = (id) => {
  return api.post(`/templates/${id}/use/`)
}

/**
 * 获取推荐的智能体模板
 */
export const getFeaturedTemplates = () => {
  return api.get('/templates/featured/')
}

/**
 * 获取官方智能体模板
 */
export const getOfficialTemplates = () => {
  return api.get('/templates/official/')
}

/**
 * 获取智能体模板分类
 */
export const getTemplateCategories = () => {
  return api.get('/templates/categories/')
}
