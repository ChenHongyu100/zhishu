<template>
  <div class="usage-statistics" :class="{ embedded }">
    <!-- 顶部导航栏 -->
	    <header v-if="!embedded" class="header">
      <button class="back-btn" @click="handleBack">
        <svg viewBox="0 0 24 24" fill="none">
          <path d="M19 12H5m7-7l-7 7 7 7" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
        </svg>
      </button>
	      <h1 class="title">{{ t('用量统计') }}</h1>
      <div class="spacer"></div>
    </header>

    <!-- 加载状态 -->
	    <div v-if="loading" class="loading">
	      <div class="spinner"></div>
	      <p>{{ t('加载中...') }}</p>
	    </div>

    <!-- 错误状态 -->
	    <div v-else-if="error" class="error">
	      <p>{{ error }}</p>
	      <button @click="fetchData" class="retry-btn">{{ t('重试') }}</button>
	    </div>

    <!-- 统计内容 -->
    <div v-else class="content">
      <!-- 时间范围选择 -->
      <div class="time-range-selector">
        <button
          v-for="range in timeRanges"
          :key="range.value"
          :class="{ active: selectedDays === range.value }"
          @click="changeTimeRange(range.value)"
          class="range-btn"
	        >
	          {{ t(range.label) }}
	        </button>
      </div>

      <!-- 总览卡片 -->
      <div class="overview-cards">
        <div class="card total">
          <div class="card-icon">
            <svg viewBox="0 0 24 24" fill="none">
              <path d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            </svg>
          </div>
	          <div class="card-content">
	            <div class="card-label">{{ t('总Tokens') }}</div>
	            <div class="card-value">{{ formatNumber(data.summary?.total_tokens || 0) }}</div>
	            <div class="card-sub">
	              {{ t('输入') }}: {{ formatNumber(data.summary?.total_input_tokens || 0) }} /
	              {{ t('输出') }}: {{ formatNumber(data.summary?.total_output_tokens || 0) }}
	            </div>
	          </div>
	        </div>

        <div class="card today">
          <div class="card-icon">
            <svg viewBox="0 0 24 24" fill="none">
              <circle cx="12" cy="12" r="10" stroke="currentColor" stroke-width="2"/>
              <path d="M12 6v6l4 2" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            </svg>
          </div>
          <div class="card-content">
            <div class="card-label">今日使用</div>
            <div class="card-value">{{ formatNumber(data.today?.total_tokens || 0) }}</div>
            <div class="card-sub">{{ data.today?.total_requests || 0 }} 次请求</div>
          </div>
        </div>

        <div class="card month">
          <div class="card-icon">
            <svg viewBox="0 0 24 24" fill="none">
              <rect x="3" y="4" width="18" height="18" rx="2" stroke="currentColor" stroke-width="2"/>
              <path d="M16 2v4m-8-4v4M3 10h18" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            </svg>
          </div>
          <div class="card-content">
            <div class="card-label">本月使用</div>
            <div class="card-value">{{ formatNumber(data.this_month?.total_tokens || 0) }}</div>
            <div class="card-sub">{{ data.this_month?.total_requests || 0 }} 次请求</div>
          </div>
        </div>
      </div>

      <!-- 按模型统计 -->
      <div class="section">
        <h2 class="section-title">
          按模型统计
          <span v-if="mergedModelStats.length > 0" class="section-subtitle">共 {{ mergedModelStats.length }} 个模型</span>
        </h2>
        <div class="model-stats">
          <div
            v-for="model in mergedModelStats"
            :key="model.model_id"
            class="model-item"
            :class="{ active: model.is_active, 'no-usage': model.total_tokens === 0 }"
          >
            <div class="model-provider">
              <div class="provider-badge" :class="`provider-${model.provider}`">
                {{ providerInfo[model.provider]?.name || model.provider }}
              </div>
              <div v-if="model.is_active" class="active-badge">
                <svg viewBox="0 0 24 24" fill="none">
                  <path d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
                </svg>
                已启用
              </div>
            </div>
            <div class="model-info">
              <div class="model-name" :title="model.model_name">{{ model.model_name }}</div>
              <div class="model-id">{{ model.model_id }}</div>
            </div>
            <div class="model-tokens">
              <div class="tokens-value" :class="{ 'zero-value': model.total_tokens === 0 }">
                {{ formatNumber(model.total_tokens) }}
              </div>
              <div class="tokens-bar">
                <div
                  class="tokens-fill"
                  :class="{ 'zero-fill': model.total_tokens === 0 }"
                  :style="{ width: getTokenPercentage(model.total_tokens) + '%' }"
                ></div>
              </div>
            </div>
            <div class="model-requests">
              <span class="request-count">{{ model.total_requests }}</span> 次
            </div>
          </div>
          <div v-if="mergedModelStats.length === 0" class="empty-state">
            <svg viewBox="0 0 24 24" fill="none" class="empty-icon">
              <path d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
            <p>暂无使用记录</p>
            <p class="empty-hint">开始聊天后，这里将显示各模型的 token 消耗统计</p>
          </div>
        </div>
      </div>

      <!-- 使用趋势图 -->
      <div class="section">
        <h2 class="section-title">使用趋势</h2>
        <div class="chart-container">
          <div class="chart-legend">
            <div
              v-for="model in chartModels"
              :key="model.model_id"
              class="legend-item"
            >
              <span class="legend-color" :style="{ background: model.color }"></span>
              <span class="legend-label">{{ model.model_name }}</span>
            </div>
          </div>
          <svg class="line-chart" viewBox="0 0 600 200" preserveAspectRatio="xMidYMid meet">
            <!-- 网格线 -->
            <g class="grid-lines">
              <line v-for="i in 5" :key="'grid-'+i"
                :x1="0" :y1="(i-1) * 50" :x2="600" :y2="(i-1) * 50"
                stroke="var(--border-color)" stroke-width="1" stroke-dasharray="4"/>
            </g>
            <!-- 每个模型的折线 -->
            <g v-for="model in chartModels" :key="'line-'+model.model_id">
              <polyline
                v-if="getLinePoints(model.model_id)"
                :points="getLinePoints(model.model_id)"
                fill="none"
                :stroke="model.color"
                stroke-width="2"
                stroke-linecap="round"
                stroke-linejoin="round"
              />
              <!-- 数据点 -->
              <circle
                v-for="(point, idx) in getDataPoints(model.model_id)"
                :key="'point-'+model.model_id+'-'+idx"
                :cx="point.x" :cy="point.y" r="3"
                :fill="model.color"
                class="data-point"
              >
                <title>{{ formatDate(point.date) }}: {{ formatNumber(point.tokens) }} tokens</title>
              </circle>
            </g>
            <!-- X轴标签 -->
            <g class="x-labels">
              <text
                v-for="(label, idx) in chartLabels"
                :key="'label-'+idx"
                :x="label.x" :y="195"
                text-anchor="middle"
                fill="var(--text-tertiary)"
                font-size="10"
              >{{ label.text }}</text>
            </g>
          </svg>
          <div v-if="chartModels.length === 0" class="empty-state">
            暂无数据
          </div>
        </div>
      </div>

    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, useAttrs } from 'vue'
import api, { getModelConfigs } from '../api'
import router from '../router'
import { useLanguage } from '../composables/useLanguage'

const { t } = useLanguage()

const props = defineProps({
  embedded: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['close'])
const attrs = useAttrs()

const handleBack = () => {
  if (props.embedded) return
  if (attrs.onClose) {
    emit('close')
    return
  }
  router.back()
}

const loading = ref(true)
const error = ref(null)
const data = ref({
  summary: {},
  today: {},
  this_month: {},
  by_model: [],
  by_date: []
})

const selectedDays = ref(30)
const modelConfigs = ref([])

const timeRanges = [
  { label: '最近7天', value: 7 },
  { label: '最近30天', value: 30 },
  { label: '最近90天', value: 90 }
]

// 模型提供商信息
const providerInfo = {
  'zhipu': { name: '智谱AI', icon: 'zhipu' },
  'openai': { name: 'OpenAI', icon: 'openai' },
  'deepseek': { name: 'DeepSeek', icon: 'deepseek' },
  'xfyun': { name: '讯飞星火', icon: 'xfyun' },
  'openrouter': { name: 'OpenRouter', icon: 'openrouter' },
  'moonshot': { name: 'Moonshot', icon: 'moonshot' },
  'siliconflow': { name: '硅基流动', icon: 'siliconflow' },
  'custom': { name: '自定义', icon: 'custom' }
}

// 模型颜色映射（用于折线图）
const modelColors = {
  'zhipu': '#3b82f6',      // 蓝色
  'openai': '#22c55e',     // 绿色
  'deepseek': '#6366f1',   // 靛蓝色
  'xfyun': '#a855f7',      // 紫色
  'openrouter': '#f97316', // 橙色
  'moonshot': '#ec4899',   // 粉色
  'siliconflow': '#14b8a6', // 青色
}

// 合并模型配置和使用统计（必须在 chartModels 之前定义）
const mergedModelStats = computed(() => {
  // 展示全部现有模型配置（无使用记录也显示为 0），并合并使用统计
  const modelMap = new Map()

  const configs = Array.isArray(modelConfigs.value) ? modelConfigs.value : []

  // 先填充所有配置（默认 0）
  configs.forEach(cfg => {
    const modelId = cfg?.model_name
    if (!modelId) return
    modelMap.set(modelId, {
      model_id: modelId,
      model_name: cfg?.name || cfg?.model_name || modelId,
      provider: cfg?.provider || 'unknown',
      total_tokens: 0,
      total_input_tokens: 0,
      total_output_tokens: 0,
      total_requests: 0,
      config_id: cfg?.id || null,
      is_active: !!cfg?.is_active
    })
  })

  // 再叠加使用量（兼容旧字段名）
  if (data.value.by_model && Array.isArray(data.value.by_model)) {
    data.value.by_model.forEach(item => {
      const rawModelId = item?.model_id
      if (!rawModelId) return

      // 兼容历史记录：旧记录可能把 provider（如 zhipu/deepseek）写进了 model_id
      const providerFallback =
        configs.find(c => c?.provider === rawModelId && c?.is_active) || configs.find(c => c?.provider === rawModelId)
      const modelId = modelMap.has(rawModelId) ? rawModelId : (providerFallback?.model_name || rawModelId)

      const totalInput = item?.total_input_tokens ?? item?.total_input ?? 0
      const totalOutput = item?.total_output_tokens ?? item?.total_output ?? 0

      if (modelMap.has(modelId)) {
        const existing = modelMap.get(modelId)
        existing.total_tokens += (item?.total_tokens || 0)
        existing.total_input_tokens += (totalInput || 0)
        existing.total_output_tokens += (totalOutput || 0)
        existing.total_requests += (item?.total_requests || 0)
        if (item?.model_name && (!existing.model_name || existing.model_name === existing.model_id)) {
          existing.model_name = item.model_name
        }
      } else {
        const cfg = configs.find(c => c?.model_name === modelId) || providerFallback
        modelMap.set(modelId, {
          model_id: modelId,
          model_name: item?.model_name || cfg?.name || modelId,
          provider: cfg?.provider || 'unknown',
          total_tokens: item?.total_tokens || 0,
          total_input_tokens: totalInput || 0,
          total_output_tokens: totalOutput || 0,
          total_requests: item?.total_requests || 0,
          config_id: cfg?.id || null,
          is_active: !!cfg?.is_active
        })
      }
    })
  }

  // 按 total_tokens 降序排序，但把启用的配置放在前面
  return Array.from(modelMap.values()).sort((a, b) => {
    if (a.is_active !== b.is_active) {
      return a.is_active ? -1 : 1
    }
    return (b.total_tokens || 0) - (a.total_tokens || 0)
  })
})

// 获取模型颜色
const getModelColor = (modelId) => {
  const model = mergedModelStats.value.find(m => m.model_id === modelId)
  if (!model) return 'var(--accent-color)'
  return modelColors[model.provider] || 'var(--accent-color)'
}

// 计算用于图表的模型列表（与按模型统计保持一致）
const chartModels = computed(() => {
  // 使用 mergedModelStats 中的模型，保持与"按模型统计"一致
  const models = mergedModelStats.value
    .filter(m => m.total_tokens > 0) // 只显示有使用记录的模型
    .map(m => ({
      model_id: m.model_id,
      model_name: m.model_name,
      color: getModelColor(m.model_id)
    }))
  console.log('chartModels:', models)
  console.log('by_date data:', data.value.by_date)
  return models
})

// 获取日期列表（用于X轴）
const chartDates = computed(() => {
  const dates = new Set()
  data.value.by_date.forEach(item => dates.add(item.date))
  return Array.from(dates).sort()
})

// 计算最大值（Y轴缩放）
const chartMaxTokens = computed(() => {
  let max = 0
  data.value.by_date.forEach(item => {
    if (item.total_tokens > max) max = item.total_tokens
  })
  return max || 1
})

// 获取折线点坐标字符串 "x1,y1 x2,y2 ..."
const getLinePoints = (modelId) => {
  const points = []
  chartDates.value.forEach((date, dateIdx) => {
    const item = data.value.by_date.find(
      d => d.date === date && d.model_id === modelId
    )
    if (item) {
      const x = (dateIdx / (chartDates.value.length - 1 || 1)) * 600
      const y = 180 - (item.total_tokens / chartMaxTokens.value) * 180
      points.push(`${x},${y}`)
    }
  })
  const result = points.join(' ')
  console.log(`getLinePoints(${modelId}):`, result)
  return result
}

// 获取数据点数组（用于绘制圆点）
const getDataPoints = (modelId) => {
  const points = []
  chartDates.value.forEach((date, dateIdx) => {
    const item = data.value.by_date.find(
      d => d.date === date && d.model_id === modelId
    )
    if (item) {
      points.push({
        x: (dateIdx / (chartDates.value.length - 1 || 1)) * 600,
        y: 180 - (item.total_tokens / chartMaxTokens.value) * 180,
        date: date,
        tokens: item.total_tokens
      })
    }
  })
  return points
}

// X轴标签
const chartLabels = computed(() => {
  return chartDates.value.map((date, idx) => ({
    x: (idx / (chartDates.value.length - 1 || 1)) * 600,
    text: formatChartLabel(date)
  }))
})

// 获取最大 token 数（用于计算百分比）
const maxTokens = computed(() => {
  if (!mergedModelStats.value || mergedModelStats.value.length === 0) return 1
  return Math.max(...mergedModelStats.value.map(m => m.total_tokens))
})

// 格式化数字
const formatNumber = (num) => {
  if (!num) return '0'
  if (num >= 1000000) {
    return (num / 1000000).toFixed(1) + 'M'
  } else if (num >= 1000) {
    return (num / 1000).toFixed(1) + 'K'
  }
  return num.toLocaleString()
}

// 格式化日期
const formatDate = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return `${date.getMonth() + 1}/${date.getDate()}`
}

// 格式化图表标签
const formatChartLabel = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return `${date.getMonth() + 1}/${date.getDate()}`
}

// 计算 token 百分比
const getTokenPercentage = (tokens) => {
  if (maxTokens.value === 0) return 0
  return (tokens / maxTokens.value) * 100
}

// 获取数据
const fetchData = async () => {
  loading.value = true
  error.value = null

  try {
    // 并行获取模型配置和token使用统计
    const [tokenUsageData, configsData] = await Promise.allSettled([
      api.get('/token-usage/', {
        params: { days: selectedDays.value }
      }),
      getModelConfigs()
    ])

    // 处理token使用数据
    if (tokenUsageData.status === 'fulfilled') {
      data.value = tokenUsageData.value
    } else {
      console.error('获取用量统计失败:', tokenUsageData.reason)
    }

    // 处理模型配置数据
    if (configsData.status === 'fulfilled') {
      // 处理返回数据可能是数组或包含results字段的对象
      modelConfigs.value = Array.isArray(configsData.value)
        ? configsData.value
        : (configsData.value?.results || [])
    } else {
      console.error('获取模型配置失败:', configsData.reason)
      modelConfigs.value = []
    }

    // 如果两者都失败，设置错误信息
    if (tokenUsageData.status === 'rejected' && configsData.status === 'rejected') {
      error.value = '获取数据失败'
    }
  } catch (err) {
    console.error('获取用量统计失败:', err)
    error.value = err.response?.data?.error || '获取数据失败'
  } finally {
    loading.value = false
  }
}

// 切换时间范围
const changeTimeRange = (days) => {
  selectedDays.value = days
  fetchData()
}

onMounted(() => {
  fetchData()
})
</script>

<style scoped>
.usage-statistics {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: var(--bg-primary);
  z-index: 1000;
  display: flex;
  flex-direction: column;
}

.usage-statistics.embedded {
  position: relative;
  top: auto;
  left: auto;
  right: auto;
  bottom: auto;
  z-index: auto;
  height: 100%;
  min-height: 0;
  background: transparent;
}

.header {
  display: flex;
  align-items: center;
  padding: 16px 24px;
  border-bottom: 1px solid var(--border-color);
  background: var(--bg-primary);
}

.back-btn {
  width: 36px;
  height: 36px;
  border: none;
  background: var(--bg-secondary);
  border-radius: 8px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
}

.back-btn:hover {
  background: var(--hover-bg);
}

.back-btn svg {
  width: 20px;
  height: 20px;
  color: var(--text-primary);
}

.title {
  flex: 1;
  font-size: 18px;
  font-weight: 600;
  color: var(--text-primary);
  text-align: center;
  margin: 0 16px;
}

.spacer {
  width: 36px;
}

.loading,
.error {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 16px;
}

.spinner {
  width: 40px;
  height: 40px;
  border: 3px solid var(--border-color);
  border-top-color: var(--accent-color);
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.retry-btn {
  padding: 10px 20px;
  background: var(--accent-color);
  color: white;
  border: none;
  border-radius: 8px;
  cursor: pointer;
  font-size: 14px;
}

.content {
  flex: 1;
  overflow-y: auto;
  padding: 24px;
}

.time-range-selector {
  display: flex;
  gap: 8px;
  margin-bottom: 24px;
}

.range-btn {
  padding: 8px 16px;
  border: 1px solid var(--border-color);
  background: var(--bg-secondary);
  color: var(--text-secondary);
  border-radius: 8px;
  cursor: pointer;
  font-size: 14px;
  transition: all 0.2s;
}

.range-btn:hover {
  background: var(--hover-bg);
}

.range-btn.active {
  background: var(--accent-bg);
  color: var(--accent-color);
  border-color: var(--accent-color);
}

.overview-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
  gap: 16px;
  margin-bottom: 32px;
}

.card {
  background: var(--bg-secondary);
  border-radius: 12px;
  padding: 20px;
  display: flex;
  align-items: center;
  gap: 16px;
  border: 1px solid var(--border-color);
}

.card-icon {
  width: 48px;
  height: 48px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.card.total .card-icon {
  background: rgba(59, 130, 246, 0.1);
  color: #3b82f6;
}

.card.today .card-icon {
  background: rgba(34, 197, 94, 0.1);
  color: #22c55e;
}

.card.month .card-icon {
  background: rgba(249, 115, 22, 0.1);
  color: #f97316;
}

.card-icon svg {
  width: 24px;
  height: 24px;
}

.card-content {
  flex: 1;
  min-width: 0;
}

.card-label {
  font-size: 13px;
  color: var(--text-secondary);
  margin-bottom: 4px;
}

.card-value {
  font-size: 24px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 4px;
}

.card-sub {
  font-size: 12px;
  color: var(--text-tertiary);
}

.section {
  margin-bottom: 32px;
}

.section-title {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 16px;
  display: flex;
  align-items: center;
  gap: 8px;
}

.section-subtitle {
  font-size: 12px;
  font-weight: 400;
  color: var(--text-tertiary);
}

.model-stats {
  background: var(--bg-secondary);
  border-radius: 12px;
  border: 1px solid var(--border-color);
  overflow: hidden;
}

.model-item {
  display: flex;
  align-items: center;
  padding: 14px 16px;
  border-bottom: 1px solid var(--border-color);
  gap: 12px;
  transition: background 0.2s;
}

.model-item:last-child {
  border-bottom: none;
}

.model-item:hover {
  background: var(--hover-bg);
}

.model-item.active {
  background: rgba(var(--accent-rgb), 0.04);
  border-left: 3px solid var(--accent-color);
  padding-left: 13px;
}

.model-item.no-usage {
  opacity: 0.7;
}

.model-provider {
  display: flex;
  flex-direction: column;
  gap: 6px;
  min-width: 90px;
  flex-shrink: 0;
}

.provider-badge {
  font-size: 11px;
  padding: 4px 8px;
  border-radius: 6px;
  background: var(--bg-tertiary);
  color: var(--text-secondary);
  border: 1px solid var(--border-color);
  text-align: center;
  font-weight: 500;
}

.provider-badge.provider-zhipu {
  background: rgba(59, 130, 246, 0.1);
  color: #3b82f6;
  border-color: rgba(59, 130, 246, 0.3);
}

.provider-badge.provider-deepseek {
  background: rgba(99, 102, 241, 0.1);
  color: #6366f1;
  border-color: rgba(99, 102, 241, 0.3);
}

.provider-badge.provider-siliconflow {
  background: rgba(34, 197, 94, 0.1);
  color: #22c55e;
  border-color: rgba(34, 197, 94, 0.3);
}

.provider-badge.provider-moonshot {
  background: rgba(249, 115, 22, 0.1);
  color: #f97316;
  border-color: rgba(249, 115, 22, 0.3);
}

.provider-badge.provider-xfyun {
  background: rgba(168, 85, 247, 0.1);
  color: #a855f7;
  border-color: rgba(168, 85, 247, 0.3);
}

.provider-badge.provider-openai {
  background: rgba(34, 197, 94, 0.1);
  color: #22c55e;
  border-color: rgba(34, 197, 94, 0.3);
}

.active-badge {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 4px;
  font-size: 10px;
  padding: 2px 6px;
  border-radius: 4px;
  background: rgba(var(--accent-rgb), 0.12);
  color: var(--accent-color);
  font-weight: 500;
}

.active-badge svg {
  width: 12px;
  height: 12px;
}

.model-info {
  flex: 1;
  min-width: 0;
}

.model-name {
  font-size: 14px;
  font-weight: 500;
  color: var(--text-primary);
  margin-bottom: 2px;
}

.model-id {
  font-size: 12px;
  color: var(--text-tertiary);
}

.model-tokens {
  width: 150px;
}

.tokens-value {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 6px;
}

.tokens-value.zero-value {
  color: var(--text-tertiary);
  font-weight: 400;
}

.tokens-bar {
  height: 6px;
  background: var(--bg-primary);
  border-radius: 3px;
  overflow: hidden;
}

.tokens-fill {
  height: 100%;
  background: var(--accent-color);
  border-radius: 3px;
  transition: width 0.3s ease;
}

.tokens-fill.zero-fill {
  background: var(--border-color);
}

.model-requests {
  font-size: 13px;
  color: var(--text-secondary);
  white-space: nowrap;
  display: flex;
  align-items: center;
  gap: 4px;
}

.request-count {
  font-weight: 600;
  color: var(--text-primary);
}

.chart-container {
  background: var(--bg-secondary);
  border-radius: 12px;
  border: 1px solid var(--border-color);
  padding: 20px;
}

.chart-legend {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin-bottom: 16px;
}

.legend-item {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: var(--text-secondary);
}

.legend-color {
  width: 12px;
  height: 12px;
  border-radius: 3px;
}

.legend-label {
  font-size: 12px;
}

.line-chart {
  width: 100%;
  height: 200px;
  display: block;
}

.data-point {
  cursor: pointer;
  transition: r 0.2s;
}

.data-point:hover {
  r: 5;
}

.x-labels text {
  font-size: 10px;
  fill: var(--text-tertiary);
}

.empty-state {
  padding: 40px;
  text-align: center;
  color: var(--text-tertiary);
  font-size: 14px;
}

.empty-state .empty-icon {
  width: 48px;
  height: 48px;
  margin: 0 auto 16px;
  opacity: 0.5;
}

.empty-state p {
  margin: 0;
}

.empty-state .empty-hint {
  margin-top: 8px;
  font-size: 12px;
  color: var(--text-tertiary);
  opacity: 0.7;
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
</style>
