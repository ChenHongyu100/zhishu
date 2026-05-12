<template>
  <div class="workflow-editor-container">
    <!-- 页面头部 -->
    <header class="editor-header">
      <div class="header-left">
        <button class="back-btn" @click="handleBack">
          <svg viewBox="0 0 24 24" fill="none">
            <path d="M15 19l-7-7 7-7" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
          </svg>
          <span>{{ t('workflow.back') }}</span>
        </button>
        <div>
          <h1 class="page-title">{{ isEdit ? t('workflow.editWorkflow') : t('workflow.createWorkflow') }}</h1>
          <p class="page-description">{{ t('workflow.description') }}</p>
        </div>
      </div>
      <div class="header-actions">
        <button class="btn-secondary" @click="handleSaveDraft">
          <svg viewBox="0 0 24 24" fill="none">
            <path d="M19 21H5a2 2 0 01-2-2V5a2 2 0 012-2h11l5 5v11a2 2 0 01-2 2z" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            <path d="M17 21v-8H7v8" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
            <path d="M7 3v5h8" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
          </svg>
          <span>{{ t('workflow.saveDraft') }}</span>
        </button>
        <button class="btn-primary" @click="handlePublish" :disabled="!canPublish">
          <svg viewBox="0 0 24 24" fill="none">
            <path d="M5 13l4 4L19 7" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
          </svg>
          <span>{{ t('workflow.publish') }}</span>
        </button>
      </div>
    </header>

    <!-- 主内容区 -->
    <div class="editor-content">
      <!-- 左侧节点面板 -->
      <aside class="nodes-panel">
        <div class="panel-header">
          <h3>{{ t('workflow.nodes') }}</h3>
        </div>
        <div class="nodes-list">
          <div
            v-for="category in nodeCategories"
            :key="category.name"
            class="node-category"
          >
            <div class="category-header">{{ category.label }}</div>
            <div class="category-nodes">
              <div
                v-for="node in category.nodes"
                :key="node.type"
                class="node-item"
                :class="[`node-${node.type}`, { dragging: draggedNode?.type === node.type }]"
                draggable="true"
                @dragstart="handleDragStart($event, node)"
                @dragend="handleDragEnd"
              >
                <div class="node-icon" :style="{ background: node.color }">
                  <span v-html="node.icon"></span>
                </div>
                <span class="node-label">{{ node.label }}</span>
              </div>
            </div>
          </div>
        </div>
      </aside>

      <!-- 中间画布区域 -->
      <main
        class="canvas-area"
        @drop="handleDrop"
        @dragover="handleDragOver"
        @dragenter="handleDragEnter"
        @dragleave="handleDragLeave"
        :class="{ 'drag-over': isDragOver }"
      >
        <!-- 画布工具栏 -->
	        <div class="canvas-toolbar">
	          <div class="toolbar-group">
	            <button class="tool-btn" @click="handleZoomIn" :title="t('workflow.zoomIn')">
              <svg viewBox="0 0 24 24" fill="none">
                <circle cx="11" cy="11" r="8" stroke="currentColor" stroke-width="2"/>
                <path d="M21 21l-4.35-4.35" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                <path d="M11 8v6m-3-3h6" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
              </svg>
            </button>
	            <button class="tool-btn" @click="handleZoomOut" :title="t('workflow.zoomOut')">
              <svg viewBox="0 0 24 24" fill="none">
                <circle cx="11" cy="11" r="8" stroke="currentColor" stroke-width="2"/>
                <path d="M21 21l-4.35-4.35" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
                <path d="M8 11h6" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
              </svg>
            </button>
            <span class="zoom-level">{{ Math.round(zoomLevel * 100) }}%</span>
          </div>
	          <div class="toolbar-group">
	            <button class="tool-btn" @click="handleAutoLayout" :title="t('workflow.autoLayout')">
              <svg viewBox="0 0 24 24" fill="none">
                <path d="M4 5a1 1 0 011-1h4a1 1 0 011 1v7a1 1 0 01-1 1H5a1 1 0 01-1-1V5zM14 5a1 1 0 011-1h4a1 1 0 011 1v7a1 1 0 01-1 1h-4a1 1 0 01-1-1V5zM14 17a1 1 0 011-1h4a1 1 0 011 1v2a1 1 0 01-1 1h-4a1 1 0 01-1-1v-2zM4 17a1 1 0 011-1h4a1 1 0 011 1v2a1 1 0 01-1 1H5a1 1 0 01-1-1v-2z" stroke="currentColor" stroke-width="2"/>
              </svg>
            </button>
	            <button class="tool-btn" @click="handleClearCanvas" :title="t('workflow.clearCanvas')">
              <svg viewBox="0 0 24 24" fill="none">
                <path d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
              </svg>
            </button>
          </div>
        </div>

        <!-- SVG 画布 -->
        <svg
          class="workflow-canvas"
          :style="{ transform: `scale(${zoomLevel})` }"
          @click="handleCanvasClick"
        >
          <!-- 连接线 -->
          <g class="connections">
            <line
              v-for="conn in connections"
              :key="`${conn.from}-${conn.to}`"
              :x1="nodes[conn.from]?.x + 120"
              :y1="nodes[conn.from]?.y + 40"
              :x2="nodes[conn.to]?.x"
              :y2="nodes[conn.to]?.y + 40"
              :class="{ active: selectedConnection === `${conn.from}-${conn.to}` }"
              @click.stop="selectConnection(conn)"
              stroke="currentColor"
              stroke-width="2"
            />
          </g>

          <!-- 节点 -->
          <g
            v-for="node in workflowNodes"
            :key="node.id"
            class="workflow-node"
            :class="{ selected: selectedNode === node.id }"
            :transform="`translate(${node.x}, ${node.y})`"
            @click.stop="selectNode(node.id)"
            @mousedown="startNodeDrag($event, node)"
          >
            <!-- 节点背景 -->
            <rect
              :width="240"
              :height="80"
              :rx="8"
              :fill="node.color || '#f0f0f0'"
              :stroke="selectedNode === node.id ? 'var(--accent-color)' : '#ddd'"
              stroke-width="2"
            />

            <!-- 节点图标 -->
            <foreignObject x="12" y="12" width="56" height="56">
              <div class="node-icon-large" :style="{ background: node.color }">
                <span v-html="node.icon"></span>
              </div>
            </foreignObject>

            <!-- 节点文本 -->
            <foreignObject x="76" y="16" width="152" height="48">
              <div class="node-content">
                <div class="node-title">{{ node.label }}</div>
                <div class="node-subtitle">{{ node.subtitle || t('workflow.node') }}</div>
              </div>
            </foreignObject>

            <!-- 输入端口 -->
            <circle
              v-if="node.id !== 'start'"
              cx="0"
              cy="40"
              r="6"
              fill="#fff"
              stroke="#999"
              stroke-width="2"
            />

            <!-- 输出端口 -->
            <circle
              v-if="node.id !== 'end'"
              cx="240"
              cy="40"
              r="6"
              fill="#fff"
              stroke="#999"
              stroke-width="2"
            />
          </g>
        </svg>
      </main>

      <!-- 右侧配置面板 -->
      <aside class="config-panel">
        <div class="panel-header">
          <h3>{{ t('workflow.config') }}</h3>
        </div>

        <!-- 节点配置 -->
        <div v-if="selectedNode && nodes[selectedNode]" class="config-content">
          <div class="config-section">
            <h4>{{ t('workflow.nodeConfig') }}</h4>
            <div class="config-field">
              <label>{{ t('workflow.nodeName') }}</label>
              <input
                v-model="nodes[selectedNode].label"
                type="text"
                class="config-input"
              />
            </div>
            <div class="config-field">
              <label>{{ t('workflow.nodeDesc') }}</label>
              <textarea
                v-model="nodes[selectedNode].description"
                class="config-textarea"
                rows="3"
              />
            </div>
          </div>

          <!-- 不同节点类型的特定配置 -->
          <div class="config-section" v-if="nodes[selectedNode].type === 'agent'">
            <h4>{{ t('workflow.agentConfig') }}</h4>
            <div class="config-field">
              <label>{{ t('workflow.selectAgent') }}</label>
              <select v-model="nodes[selectedNode].config.agentId" class="config-select">
                <option value="">{{ t('workflow.selectAgentPlaceholder') }}</option>
                <option v-for="agent in agents" :key="agent.id" :value="agent.id">
                  {{ agent.name }}
                </option>
              </select>
            </div>
          </div>

          <div class="config-section" v-if="nodes[selectedNode].type === 'condition'">
            <h4>{{ t('workflow.conditionConfig') }}</h4>
            <div class="config-field">
              <label>{{ t('workflow.conditionExpression') }}</label>
              <textarea
                v-model="nodes[selectedNode].config.expression"
                class="config-textarea code-editor"
                rows="4"
                :placeholder="t('workflow.conditionPlaceholder')"
              />
            </div>
          </div>

          <div class="config-section" v-if="nodes[selectedNode].type === 'llm'">
            <h4>{{ t('workflow.llmConfig') }}</h4>
            <div class="config-field">
              <label>{{ t('workflow.prompt') }}</label>
              <textarea
                v-model="nodes[selectedNode].config.prompt"
                class="config-textarea code-editor"
                rows="6"
                :placeholder="t('workflow.promptPlaceholder')"
              />
            </div>
          </div>

          <div class="config-actions">
            <button class="btn-danger" @click="deleteSelectedNode">
              <svg viewBox="0 0 24 24" fill="none">
                <path d="M19 7l-.867 12.142A2 2 0 0116.138 21H7.862a2 2 0 01-1.995-1.858L5 7m5 4v6m4-6v6m1-10V4a1 1 0 00-1-1h-4a1 1 0 00-1 1v3M4 7h16" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
              </svg>
              <span>{{ t('workflow.deleteNode') }}</span>
            </button>
          </div>
        </div>

        <!-- 空状态 -->
        <div v-else class="config-empty">
          <svg viewBox="0 0 24 24" fill="none">
            <path d="M9 3v2m6-2v2M9 19v2m6-2v2M5 9H3m2 6H3m18-6h-2m2 6h-2M7 19h10a2 2 0 002-2V7a2 2 0 00-2-2H7a2 2 0 00-2 2v10a2 2 0 002 2zM9 9h6m-6 4h6m-6 4h6" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
          </svg>
          <p>{{ t('workflow.selectNodeHint') }}</p>
        </div>
      </aside>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useLanguage } from '../composables/useLanguage'
import router from '../router'

const { t } = useLanguage()

// 状态
const isEdit = ref(false)
const workflowNodes = ref([])
const connections = ref([])
const nodes = ref({})
const selectedNode = ref(null)
const selectedConnection = ref(null)
const draggedNode = ref(null)
const isDragOver = ref(false)
const zoomLevel = ref(1)

// 拖拽相关
const draggingNodeId = ref(null)
const dragOffset = ref({ x: 0, y: 0 })

// 节点分类
const nodeCategories = [
  {
    name: 'basic',
    label: '基础节点',
    nodes: [
      {
        type: 'start',
        label: '开始',
        icon: '<svg viewBox="0 0 24 24" fill="none"><circle cx="12" cy="12" r="10" stroke="white" stroke-width="2"/></svg>',
        color: '#10b981'
      },
      {
        type: 'end',
        label: '结束',
        icon: '<svg viewBox="0 0 24 24" fill="none"><circle cx="12" cy="12" r="10" stroke="white" stroke-width="2"/></svg>',
        color: '#ef4444'
      },
      {
        type: 'agent',
        label: '智能体',
        icon: '<svg viewBox="0 0 24 24" fill="none"><path d="M12 2a2 2 0 012 2c0 .74-.4 1.39-1 1.73V7h1a7 7 0 017 7h1a1 1 0 011 1v3a1 1 0 01-1 1h-1v1a2 2 0 01-2 2H5a2 2 0 01-2-2v-1H2a1 1 0 01-1-1v-3a1 1 0 011-1h1a7 7 0 017-7h1V5.73c-.6-.34-1-.99-1-1.73a2 2 0 012-2" stroke="white" stroke-width="2"/></svg>',
        color: '#3b82f6'
      },
      {
        type: 'llm',
        label: 'LLM',
        icon: '<svg viewBox="0 0 24 24" fill="none"><path d="M8 12h.01M12 12h.01M16 12h.01M21 12c0 4.418-4.03 8-9 8a9.863 9.863 0 01-4.255-.949L3 20l1.395-3.72C3.512 15.042 3 13.574 3 12c0-4.418 4.03-8 9-8s9 3.582 9 8z" stroke="white" stroke-width="2"/></svg>',
        color: '#8b5cf6'
      }
    ]
  },
  {
    name: 'logic',
    label: '逻辑节点',
    nodes: [
      {
        type: 'condition',
        label: '条件分支',
        icon: '<svg viewBox="0 0 24 24" fill="none"><path d="M8 7h8m-8 5h8m-8 5h8M5 3h14a2 2 0 012 2v14a2 2 0 01-2 2H5a2 2 0 01-2-2V5a2 2 0 012-2z" stroke="white" stroke-width="2"/></svg>',
        color: '#f59e0b'
      },
      {
        type: 'loop',
        label: '循环',
        icon: '<svg viewBox="0 0 24 24" fill="none"><path d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" stroke="white" stroke-width="2"/></svg>',
        color: '#ec4899'
      }
    ]
  },
  {
    name: 'data',
    label: '数据节点',
    nodes: [
      {
        type: 'input',
        label: '输入',
        icon: '<svg viewBox="0 0 24 24" fill="none"><path d="M11 17h2m-2-4h2m-2-4h2M5 21h14a2 2 0 002-2V5a2 2 0 00-2-2H5a2 2 0 00-2 2v14a2 2 0 002 2z" stroke="white" stroke-width="2"/></svg>',
        color: '#06b6d4'
      },
      {
        type: 'output',
        label: '输出',
        icon: '<svg viewBox="0 0 24 24" fill="none"><path d="M9 17v-2m3 2v-4m3 4v-6m2 10H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" stroke="white" stroke-width="2"/></svg>',
        color: '#14b8a6'
      },
      {
        type: 'transform',
        label: '数据转换',
        icon: '<svg viewBox="0 0 24 24" fill="none"><path d="M4 4v5h.582m0 0a8.001 8.001 0 0115.356 2M4.582 9H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" stroke="white" stroke-width="2"/></svg>',
        color: '#6366f1'
      }
    ]
  }
]

// 智能体列表（模拟数据）
const agents = ref([
  { id: 1, name: '会议记录助手' },
  { id: 2, name: '文档总结专家' },
  { id: 3, name: '客户问答助手' }
])

// 是否可以发布
const canPublish = computed(() => {
  return workflowNodes.value.length >= 2 // 至少有开始和结束节点
})

// 节点ID计数器
let nodeIdCounter = 0

// 生成节点ID
const generateNodeId = () => {
  return `node_${++nodeIdCounter}`
}

// 拖拽开始
const handleDragStart = (e, node) => {
  draggedNode.value = node
  e.dataTransfer.effectAllowed = 'copy'
}

// 拖拽结束
const handleDragEnd = () => {
  draggedNode.value = null
}

// 拖拽经过
const handleDragOver = (e) => {
  e.preventDefault()
  e.dataTransfer.dropEffect = 'copy'
}

// 拖拽进入
const handleDragEnter = (e) => {
  e.preventDefault()
  isDragOver.value = true
}

// 拖拽离开
const handleDragLeave = (e) => {
  if (e.target.classList.contains('canvas-area')) {
    isDragOver.value = false
  }
}

// 放置节点
const handleDrop = (e) => {
  e.preventDefault()
  isDragOver.value = false

  if (!draggedNode.value) return

  const canvas = e.currentTarget
  const rect = canvas.getBoundingClientRect()
  const x = (e.clientX - rect.left) / zoomLevel.value - 120
  const y = (e.clientY - rect.top) / zoomLevel.value - 40

  const nodeId = generateNodeId()
  const newNode = {
    id: nodeId,
    type: draggedNode.value.type,
    label: draggedNode.value.label,
    icon: draggedNode.value.icon,
    color: draggedNode.value.color,
    x: Math.max(0, x),
    y: Math.max(0, y),
    config: {}
  }

  nodes.value[nodeId] = newNode
  workflowNodes.value.push(newNode)
}

// 选择节点
const selectNode = (nodeId) => {
  selectedNode.value = nodeId
  selectedConnection.value = null
}

// 开始拖拽节点
const startNodeDrag = (e, node) => {
  if (e.button !== 0) return // 只响应左键

  draggingNodeId.value = node.id
  const canvas = e.currentTarget.closest('.workflow-canvas')
  const rect = canvas.getBoundingClientRect()
  dragOffset.value = {
    x: (e.clientX - rect.left) / zoomLevel.value - node.x,
    y: (e.clientY - rect.top) / zoomLevel.value - node.y
  }

  const handleMouseMove = (e) => {
    if (!draggingNodeId.value) return

    const canvas = e.currentTarget.closest('.workflow-canvas')
    const rect = canvas.getBoundingClientRect()
    const x = (e.clientX - rect.left) / zoomLevel.value - dragOffset.value.x
    const y = (e.clientY - rect.top) / zoomLevel.value - dragOffset.value.y

    nodes.value[draggingNodeId.value].x = Math.max(0, x)
    nodes.value[draggingNodeId.value].y = Math.max(0, y)
  }

  const handleMouseUp = () => {
    draggingNodeId.value = null
    document.removeEventListener('mousemove', handleMouseMove)
    document.removeEventListener('mouseup', handleMouseUp)
  }

  document.addEventListener('mousemove', handleMouseMove)
  document.addEventListener('mouseup', handleMouseUp)
}

// 选择连接
const selectConnection = (conn) => {
  selectedConnection.value = `${conn.from}-${conn.to}`
  selectedNode.value = null
}

// 点击画布
const handleCanvasClick = (e) => {
  if (e.target.classList.contains('workflow-canvas')) {
    selectedNode.value = null
    selectedConnection.value = null
  }
}

// 删除选中节点
const deleteSelectedNode = () => {
  if (!selectedNode.value) return

  const nodeId = selectedNode.value
  delete nodes.value[nodeId]
  workflowNodes.value = workflowNodes.value.filter(n => n.id !== nodeId)
  connections.value = connections.value.filter(c => c.from !== nodeId && c.to !== nodeId)
  selectedNode.value = null
}

// 缩放
const handleZoomIn = () => {
  zoomLevel.value = Math.min(zoomLevel.value + 0.1, 2)
}

const handleZoomOut = () => {
  zoomLevel.value = Math.max(zoomLevel.value - 0.1, 0.3)
}

// 自动布局
const handleAutoLayout = () => {
  let y = 100
  workflowNodes.value.forEach((node, index) => {
    node.x = 100 + (index % 3) * 300
    node.y = y + Math.floor(index / 3) * 150
  })
}

// 清空画布
const handleClearCanvas = () => {
  if (confirm(t('workflow.confirmClear'))) {
    workflowNodes.value = []
    connections.value = []
    nodes.value = {}
    selectedNode.value = null
    selectedConnection.value = null
  }
}

// 返回
const handleBack = () => {
  router.back()
}

// 保存草稿
const handleSaveDraft = () => {
  // TODO: 调用 API 保存草稿
  console.log('保存草稿')
}

// 发布
const handlePublish = () => {
  // TODO: 调用 API 发布工作流
  console.log('发布工作流')
}

// 初始化
onMounted(() => {
  // 如果是编辑模式，加载工作流数据
  if (router.params.workflowId) {
    isEdit.value = true
    // TODO: 加载工作流数据
  }
})
</script>

<style scoped>
.workflow-editor-container {
  height: 100%;
  display: flex;
  flex-direction: column;
  background: var(--bg-secondary);
}

.editor-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  padding: 20px 24px;
  background: var(--bg-primary);
  border-bottom: 1px solid var(--border-color);
}

.header-left {
  display: flex;
  gap: 16px;
  align-items: flex-start;
}

.back-btn {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  background: transparent;
  border: 1px solid var(--border-color);
  border-radius: 8px;
  color: var(--text-secondary);
  cursor: pointer;
  transition: all 0.2s;
}

.back-btn:hover {
  background: var(--hover-bg);
  color: var(--text-primary);
}

.back-btn svg {
  width: 18px;
  height: 18px;
}

.page-title {
  font-size: 20px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 4px 0;
}

.page-description {
  font-size: 14px;
  color: var(--text-secondary);
  margin: 0;
}

.header-actions {
  display: flex;
  gap: 12px;
}

.btn-secondary, .btn-primary {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 16px;
  border-radius: 8px;
  font-size: 14px;
  font-weight: 500;
  cursor: pointer;
  transition: all 0.2s;
}

.btn-secondary {
  background: transparent;
  border: 1px solid var(--border-color);
  color: var(--text-primary);
}

.btn-secondary:hover {
  background: var(--hover-bg);
}

.btn-primary {
  background: var(--accent-color);
  border: none;
  color: white;
}

.btn-primary:hover:not(:disabled) {
  opacity: 0.9;
}

.btn-primary:disabled {
  opacity: 0.5;
  cursor: not-allowed;
}

.btn-secondary svg, .btn-primary svg {
  width: 16px;
  height: 16px;
}

.editor-content {
  flex: 1;
  display: grid;
  grid-template-columns: 280px 1fr 320px;
  overflow: hidden;
}

/* 左侧节点面板 */
.nodes-panel {
  background: var(--bg-primary);
  border-right: 1px solid var(--border-color);
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.panel-header {
  padding: 16px;
  border-bottom: 1px solid var(--border-color);
}

.panel-header h3 {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
}

.nodes-list {
  flex: 1;
  overflow-y: auto;
  padding: 12px;
}

.node-category {
  margin-bottom: 16px;
}

.category-header {
  font-size: 12px;
  font-weight: 600;
  color: var(--text-tertiary);
  text-transform: uppercase;
  margin-bottom: 8px;
}

.category-nodes {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.node-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px 12px;
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-radius: 8px;
  cursor: grab;
  transition: all 0.2s;
}

.node-item:hover {
  border-color: var(--accent-color);
}

.node-item.dragging {
  opacity: 0.5;
}

.node-item .node-icon {
  width: 32px;
  height: 32px;
  border-radius: 6px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.node-item .node-icon svg {
  width: 16px;
  height: 16px;
}

.node-label {
  font-size: 13px;
  font-weight: 500;
  color: var(--text-primary);
}

/* 中间画布区域 */
.canvas-area {
  position: relative;
  background: var(--bg-tertiary);
  background-image:
    linear-gradient(var(--border-color) 1px, transparent 1px),
    linear-gradient(90deg, var(--border-color) 1px, transparent 1px);
  background-size: 20px 20px;
  overflow: hidden;
}

.canvas-area.drag-over {
  background-color: var(--accent-bg);
}

.canvas-toolbar {
  position: absolute;
  top: 16px;
  left: 50%;
  transform: translateX(-50%);
  display: flex;
  gap: 8px;
  padding: 8px;
  background: var(--bg-primary);
  border-radius: 8px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.toolbar-group {
  display: flex;
  gap: 4px;
  padding: 0 8px;
}

.toolbar-group:not(:last-child) {
  border-right: 1px solid var(--border-color);
}

.tool-btn {
  width: 32px;
  height: 32px;
  padding: 0;
  background: transparent;
  border: none;
  border-radius: 6px;
  color: var(--text-secondary);
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.2s;
}

.tool-btn:hover {
  background: var(--hover-bg);
  color: var(--text-primary);
}

.tool-btn svg {
  width: 16px;
  height: 16px;
}

.zoom-level {
  display: flex;
  align-items: center;
  padding: 0 8px;
  font-size: 12px;
  color: var(--text-secondary);
}

.workflow-canvas {
  width: 100%;
  height: 100%;
  transform-origin: 0 0;
}

.workflow-node {
  cursor: move;
}

.workflow-node.selected rect {
  stroke: var(--accent-color);
  stroke-width: 3;
}

.workflow-node line {
  stroke: var(--border-color);
}

.connections line {
  stroke: var(--border-color);
  cursor: pointer;
  transition: stroke 0.2s;
}

.connections line:hover {
  stroke: var(--accent-color);
}

.connections line.active {
  stroke: var(--accent-color);
  stroke-width: 3;
}

.node-icon-large {
  width: 48px;
  height: 48px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.node-icon-large svg {
  width: 24px;
  height: 24px;
}

.node-content {
  padding: 4px 0;
}

.node-title {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 4px;
}

.node-subtitle {
  font-size: 12px;
  color: var(--text-secondary);
}

/* 右侧配置面板 */
.config-panel {
  background: var(--bg-primary);
  border-left: 1px solid var(--border-color);
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.config-content {
  flex: 1;
  overflow-y: auto;
  padding: 16px;
}

.config-section {
  margin-bottom: 24px;
}

.config-section h4 {
  font-size: 13px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0 0 16px 0;
}

.config-field {
  margin-bottom: 16px;
}

.config-field label {
  display: block;
  font-size: 12px;
  font-weight: 500;
  color: var(--text-secondary);
  margin-bottom: 8px;
}

.config-input, .config-select, .config-textarea {
  width: 100%;
  padding: 8px 12px;
  background: var(--bg-secondary);
  border: 1px solid var(--border-color);
  border-radius: 6px;
  font-size: 13px;
  color: var(--text-primary);
  transition: all 0.2s;
}

.config-input:focus, .config-select:focus, .config-textarea:focus {
  outline: none;
  border-color: var(--accent-color);
}

.config-textarea {
  resize: vertical;
  min-height: 60px;
}

.code-editor {
  font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', monospace;
  font-size: 12px;
}

.config-actions {
  display: flex;
  gap: 12px;
  padding-top: 16px;
  border-top: 1px solid var(--border-color);
}

.btn-danger {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 16px;
  background: rgba(244, 67, 54, 0.1);
  border: 1px solid var(--danger-color);
  border-radius: 8px;
  font-size: 13px;
  font-weight: 500;
  color: var(--danger-color);
  cursor: pointer;
  transition: all 0.2s;
}

.btn-danger:hover {
  background: var(--danger-color);
  color: white;
}

.btn-danger svg {
  width: 16px;
  height: 16px;
}

.config-empty {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 40px;
  text-align: center;
}

.config-empty svg {
  width: 64px;
  height: 64px;
  color: var(--text-tertiary);
  margin-bottom: 16px;
}

.config-empty p {
  font-size: 14px;
  color: var(--text-secondary);
  margin: 0;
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
