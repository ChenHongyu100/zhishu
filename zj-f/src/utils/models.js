export const BUILTIN_MODELS = [
  {
    id: 'zhipu',
    name: '智谱 GLM',
    icon: 'zhipu',
    description: '智谱AI大模型，适合中文对话',
    provider: 'zhipu',
    status: 'active'
  },
  {
    id: 'siliconflow',
    name: '硅基流动',
    icon: 'siliconflow',
    description: '硅基流动（OpenAI 兼容）代理/模型服务',
    provider: 'siliconflow',
    status: 'active'
  },
  {
    id: 'xfyun',
    name: '讯飞星火',
    icon: 'xfyun',
    description: '科大讯飞星火认知大模型',
    provider: 'xfyun',
    status: 'active'
  },
  {
    id: 'moonshot',
    name: 'Moonshot AI',
    icon: 'moonshot',
    description: 'Kimi 智能助手，擅长长文本理解',
    provider: 'moonshot',
    status: 'active'
  },
  {
    id: 'deepseek',
    name: 'DeepSeek R1',
    icon: 'deepseek',
    description: 'DeepSeek R1 推理模型，支持深度思考',
    provider: 'deepseek',
    status: 'active'
  }
]

// 无已移除的模型
export const isRemovedModel = (model) => false

export const normalizeModelStatus = (status) => (status === 'inactive' ? 'inactive' : 'active')

export const normalizeModel = (model) => {
  const normalized = { ...(model || {}) }
  normalized.id = String(normalized.id ?? '').trim()
  normalized.name = String(normalized.name ?? '').trim()
  normalized.icon = normalized.icon ?? 'custom'
  normalized.description = String(normalized.description ?? '').trim()
  normalized.provider = String(normalized.provider ?? '').trim() || 'custom'
  normalized.status = normalizeModelStatus(normalized.status)
  return normalized
}

export const dedupeModelsById = (models) => {
  const seen = new Set()
  const unique = []
  for (const raw of Array.isArray(models) ? models : []) {
    const model = normalizeModel(raw)
    if (!model.id) continue
    if (isRemovedModel(model)) continue
    if (seen.has(model.id)) continue
    seen.add(model.id)
    unique.push(model)
  }
  return unique
}

export const sortConfiguredModels = (models) => {
  const builtinOrder = new Map(BUILTIN_MODELS.map((m, i) => [m.id, i]))
  return [...(Array.isArray(models) ? models : [])].sort((a, b) => {
    const aIsBuiltin = builtinOrder.has(a.id)
    const bIsBuiltin = builtinOrder.has(b.id)
    if (aIsBuiltin && bIsBuiltin) return builtinOrder.get(a.id) - builtinOrder.get(b.id)
    if (aIsBuiltin) return -1
    if (bIsBuiltin) return 1
    return String(a.name).localeCompare(String(b.name), 'zh-Hans-CN')
  })
}

export const loadConfiguredModelsFromStorage = () => {
  try {
    const raw = localStorage.getItem('configuredModels')
    if (!raw) return [...BUILTIN_MODELS]
    const parsed = JSON.parse(raw)
    if (!Array.isArray(parsed)) return [...BUILTIN_MODELS]
    const sanitized = sortConfiguredModels(dedupeModelsById(parsed))
    return sanitized.length > 0 ? sanitized : [...BUILTIN_MODELS]
  } catch {
    return [...BUILTIN_MODELS]
  }
}

export const saveConfiguredModelsToStorage = (models) => {
  const sanitized = sortConfiguredModels(dedupeModelsById(models))
  localStorage.setItem('configuredModels', JSON.stringify(sanitized))
  return sanitized
}

const normalizePendingItem = (item) => {
  if (!item) return null
  if (item.modelData) {
    const modelData = normalizeModel(item.modelData)
    if (!modelData.id || isRemovedModel(modelData)) return null
    return { ...item, modelData }
  }
  if (item.id) {
    const modelData = normalizeModel(item)
    if (!modelData.id || isRemovedModel(modelData)) return null
    return { modelData }
  }
  return null
}

export const syncPendingWithConfigured = (pendingModels, configuredModels) => {
  const configuredIds = new Set((Array.isArray(configuredModels) ? configuredModels : []).map((m) => m.id))
  const unique = []
  const seen = new Set()
  for (const raw of Array.isArray(pendingModels) ? pendingModels : []) {
    const normalized = normalizePendingItem(raw)
    if (!normalized) continue
    const id = normalized.modelData.id
    if (configuredIds.has(id)) continue
    if (seen.has(id)) continue
    seen.add(id)
    unique.push(normalized)
  }

  for (const builtin of BUILTIN_MODELS) {
    if (configuredIds.has(builtin.id)) continue
    if (seen.has(builtin.id)) continue
    seen.add(builtin.id)
    unique.push({ modelData: builtin })
  }
  return unique
}

export const loadPendingModelsFromStorage = (configuredModels) => {
  try {
    const raw = localStorage.getItem('pendingModels')
    const parsed = raw ? JSON.parse(raw) : []
    return syncPendingWithConfigured(Array.isArray(parsed) ? parsed : [], configuredModels)
  } catch {
    return syncPendingWithConfigured([], configuredModels)
  }
}

export const savePendingModelsToStorage = (pendingModels, configuredModels) => {
  const sanitized = syncPendingWithConfigured(pendingModels, configuredModels)
  localStorage.setItem('pendingModels', JSON.stringify(sanitized))
  return sanitized
}

export const migrateModelStorage = () => {
  try {
    const configured = saveConfiguredModelsToStorage(loadConfiguredModelsFromStorage())
    const pending = savePendingModelsToStorage(loadPendingModelsFromStorage(configured), configured)

    const selectedRaw = localStorage.getItem('selectedModel')
    if (selectedRaw) {
      try {
        const selected = JSON.parse(selectedRaw)
        if (isRemovedModel(selected)) {
          localStorage.removeItem('selectedModel')
        }
      } catch {
        localStorage.removeItem('selectedModel')
      }
    }

    return { configured, pending }
  } catch {
    return { configured: [...BUILTIN_MODELS], pending: []  }
  }
}

export const ensureBuiltinModelsInStorage = () => {
  try {
    const configured = loadConfiguredModelsFromStorage()
    const configuredIds = new Set(configured.map(m => m.id))
    const builtinIds = new Set(BUILTIN_MODELS.map(m => m.id))
    
    let needsUpdate = false
    const updated = [...configured]
    
    for (const builtin of BUILTIN_MODELS) {
      if (!configuredIds.has(builtin.id)) {
        updated.push(builtin)
        needsUpdate = true
      }
    }
    
    if (needsUpdate) {
      saveConfiguredModelsToStorage(updated)
    }
    
    return updated
  } catch {
    return [...BUILTIN_MODELS]
  }
}
