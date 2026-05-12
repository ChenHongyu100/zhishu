<template>
  <div class="usage-tab">
    <div v-if="usageLoading" class="loading-state">
      <div class="spinner"></div>
      <p>加载中...</p>
    </div>

    <div v-else-if="!usageData" class="empty-state">
      <svg viewBox="0 0 24 24" fill="none">
        <path d="M9.172 16.172a4 4 0 015.656 0M9 10h.01M15 10h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
      </svg>
      <p>暂无用量数据</p>
    </div>

    <div v-else class="usage-content">
      <!-- 时间范围选择 -->
      <div class="time-range-selector">
        <button
          v-for="range in timeRanges"
          :key="range.value"
          :class="{ active: selectedDays === range.value }"
          @click="$emit('change-days', range.value)"
          class="range-btn"
        >
          {{ range.label }}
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
            <div class="card-label">总Tokens</div>
            <div class="card-value">{{ formatNumber(usageData.summary?.total_tokens || 0) }}</div>
            <div class="card-sub">
              输入: {{ formatNumber(usageData.summary?.total_input_tokens || 0) }} /
              输出: {{ formatNumber(usageData.summary?.total_output_tokens || 0) }}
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
            <div class="card-value">{{ formatNumber(usageData.today?.total_tokens || 0) }}</div>
            <div class="card-sub">{{ usageData.today?.total_requests || 0 }} 次请求</div>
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
            <div class="card-value">{{ formatNumber(usageData.this_month?.total_tokens || 0) }}</div>
            <div class="card-sub">{{ usageData.this_month?.total_requests || 0 }} 次请求</div>
          </div>
        </div>
      </div>

      <!-- 按模型统计 -->
      <div class="section">
        <h3 class="section-title">按模型统计</h3>
        <div class="model-stats">
          <div
            v-for="model in usageData.by_model"
            :key="model.model_id"
            class="model-item"
          >
            <div class="model-info">
              <div class="model-name">{{ model.model_name || model.model_id }}</div>
              <div class="model-id">{{ model.model_id }}</div>
            </div>
            <div class="model-tokens">
              <div class="tokens-value">{{ formatNumber(model.total_tokens) }}</div>
            </div>
            <div class="model-requests">
              <span class="request-count">{{ model.total_requests }}</span> 次
            </div>
          </div>
          <div v-if="!usageData.by_model || usageData.by_model.length === 0" class="empty-models">
            <p>暂无使用记录</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
const props = defineProps({
  user: Object,
  usageData: Object,
  usageLoading: Boolean,
  selectedDays: Number
})

const emit = defineEmits(['change-days'])

const timeRanges = [
  { label: '最近7天', value: 7 },
  { label: '最近30天', value: 30 },
  { label: '最近90天', value: 90 }
]

const formatNumber = (num) => {
  if (!num) return '0'
  if (num >= 1000000) {
    return (num / 1000000).toFixed(1) + 'M'
  } else if (num >= 1000) {
    return (num / 1000).toFixed(1) + 'K'
  }
  return num.toLocaleString()
}
</script>

<style scoped>
.usage-tab {
  height: 100%;
  overflow-y: auto;
}

.loading-state,
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100%;
  color: var(--text-tertiary);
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

.empty-state svg {
  width: 64px;
  height: 64px;
  margin-bottom: 16px;
}

.usage-content {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.time-range-selector {
  display: flex;
  gap: 8px;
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
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 16px;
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
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.section-title {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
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
  gap: 16px;
}

.model-item:last-child {
  border-bottom: none;
}

.model-item:hover {
  background: var(--hover-bg);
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
  width: 120px;
}

.tokens-value {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
}

.model-requests {
  font-size: 13px;
  color: var(--text-secondary);
  white-space: nowrap;
}

.request-count {
  font-weight: 600;
  color: var(--text-primary);
}

.empty-models {
  padding: 40px;
  text-align: center;
  color: var(--text-tertiary);
  font-size: 14px;
}
</style>
