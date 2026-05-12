import { ref, computed } from 'vue'

// 语言状态（全局响应式）
// 默认以中文为主；用户可在设置中切换或选择“跟随系统”
const currentLanguage = ref(localStorage.getItem('language') || 'zh-CN')

// 强制更新标记
const updateTrigger = ref(0)

// 语言包
const translations = {
  'zh-CN': {
    // 通用
    'app.title': '知枢',
    'nav.chat': '对话',
    'nav.workbench': '工作台',
    'nav.agentBuilder': '智能体构建',
    'nav.workflow': '工作流',
    'nav.plugins': '插件管理',
    'nav.knowledge': '知识库',
    'nav.config': '配置',
    'common.confirm': '确定',
    'common.cancel': '取消',
    'common.save': '保存',
    'common.delete': '删除',
    'common.close': '关闭',
    'common.edit': '编辑',
    'common.enable': '启用',
    'common.noDescription': '暂无描述',
    'common.custom': '自定义',
    'common.networkError': '网络连接错误',
    'common.error': '错误: {message}',
    
    // 侧边栏
    'sidebar.newChat': '新对话',
    'sidebar.noConversations': '暂无对话记录',
    'sidebar.settings': '设置',
    'sidebar.logout': '退出登录',
    'sidebar.openConfig': '打开配置',
    'sidebar.collapseSidebar': '收起侧边栏',
    'sidebar.startNewChat': '开始新对话...',
    'sidebar.deleteConversation': '删除对话',
    'sidebar.deleteConversationConfirm': '确定要删除这个对话吗？',
    'sidebar.logoutConfirm': '确定要退出登录吗？',

    // 时间
    'time.justNow': '刚刚',
    'time.minutesAgo': '{count}分钟前',
    'time.hoursAgo': '{count}小时前',
    'time.daysAgo': '{count}天前',
    
    // 聊天
    'chat.inputPlaceholder': '发消息或输入 / 选择技能',
    'chat.send': '发送',
    'chat.stop': '终止',
    'chat.stopConversation': '终止对话',
    'chat.greeting.morning': '早上好',
    'chat.greeting.noon': '中午好',
    'chat.greeting.afternoon': '下午好',
    'chat.greeting.evening': '晚上好',
    'chat.greeting.night': '夜深了',
    'chat.openSidebar': '打开侧边栏',
    'chat.newChat': '新对话',
    'chat.copy': '复制',
    'chat.copied': '已复制',
    'chat.copyFailed': '失败',
    'chat.fileSelected': '📎 已选择文档: {name}',
    'chat.thinking': '思考中...',
    'chat.thoughtComplete': '已思考（用时 {seconds} 秒）',
    'chat.stopped': '对话已终止',
    'chat.failed': '对话失败: {message}',
    'chat.streamFailed': '流式请求失败: {message}',
    'chat.uploadDoc': '上传文档',
    'chat.noModelsAvailable': '暂无可用模型',
    'chat.switchModel': '切换模型',
    'chat.noModel': '暂无模型',
    'chat.selectModel': '选择模型',
    'chat.deepThink': '深度思考',
    'chat.deepThinkOn': '深度思考已开启',
    'chat.deepThinkOff': '开启深度思考',

    // 文档处理/分析
    'doc.process.action': '处理文档',
    'doc.process.start': '开始处理文档...',
    'doc.process.done': '处理完成！',
    'doc.process.replacedCount': '共替换 {count} 处内容',
    'doc.process.variables': '变量列表: {list}',
    'doc.process.failed': '处理失败: {message}',
    'doc.analyze.action': 'AI分析',
    'doc.analyze.start': '正在调用 AI 进行分析...',

    // 知识库
    'kb.label': '知识库',
    'kb.title': '知识库问答',
    'kb.selectedCount': '已选择 {count} 个知识库',
    'kb.emptyHint': '暂无知识库，请先在“知识库”页面创建。',
    'kb.topK': '检索条数',
    'kb.maxChunks': '引用片段',
    'kb.hybrid': '混合检索（向量 + 关键词）',
    'kb.tipOn': '知识库问答已开启',
    'kb.tipOff': '知识库问答已关闭',

    // 设置
    'settings.title': '系统设置',
    'settings.general': '通用设置',
    'settings.account': '账号管理',
    'settings.permissions': '权限管理',
    'settings.modelManagement': '模型管理',
    'settings.data': '数据管理',
    'settings.terms': '服务协议',
    'settings.theme': '主题',
    'settings.themeColor': '主题色',
    'settings.theme.light': '浅色',
    'settings.theme.dark': '深色',
    'settings.theme.system': '跟随系统',
    'settings.language': '语言',
    'settings.language.auto': '跟随系统',
    'settings.language.zhCN': '简体中文',
    'settings.language.zhTW': '繁體中文',
    'settings.language.en': 'English',
    'settings.exportData': '导出数据',
    'settings.clearData': '清除所有数据',
    'settings.clearDataConfirm': '确定要清除所有数据吗？此操作不可恢复！',
    'settings.dataCleared': '数据已清除',

    // 工作台
    'workbench.title': '工作台',
    'workbench.description': '管理和配置您的 AI 智能体',
    'workbench.createAgent': '创建智能体',
    'workbench.totalAgents': '智能体总数',
    'workbench.activeAgents': '活跃智能体',
    'workbench.totalConversations': '对话总数',
    'workbench.todayCalls': '今日调用',
    'workbench.myAgents': '我的智能体',
    'workbench.active': '活跃',
    'workbench.inactive': '未激活',
    'workbench.noDescription': '暂无描述',
    'workbench.uses': '次使用',
    'workbench.noAgents': '暂无智能体',
    'workbench.noAgentsDesc': '您还没有创建任何智能体，点击下方按钮开始创建',
    'workbench.createFirstAgent': '创建第一个智能体',
    'workbench.startChat': '开始对话',

    // 工作流
    'workflow.zoomIn': '放大',
    'workflow.zoomOut': '缩小',
    'workflow.autoLayout': '自动布局',
    'workflow.clearCanvas': '清空画布',

    // 插件管理
    'plugins.title': '插件管理',
    'plugins.description': '管理和配置系统插件，扩展平台功能',
    'plugins.searchPlaceholder': '搜索插件...',
    'plugins.install': '安装插件',
    'plugins.installed': '已安装',
    'plugins.enabled': '已启用',
    'plugins.disabled': '已禁用',
    'plugins.enable': '启用',
    'plugins.disable': '禁用',
    'plugins.config': '配置',
    'plugins.uninstall': '卸载',
    'plugins.version': '版本',
    'plugins.tabInstalled': '已安装',
    'plugins.tabMarketplace': '插件市场',
    'plugins.tabDeveloper': '开发者',
    'plugins.createPlugin': '创建插件',
    'plugins.createPluginDesc': '使用插件开发工具创建自定义插件',
    'plugins.create': '创建',
    'plugins.pluginDevGuide': '插件开发指南',
    'plugins.devGuide1': '定义插件元数据和配置',
    'plugins.devGuide2': '实现插件核心功能',
    'plugins.devGuide3': '测试和发布插件',
    'plugins.viewDocs': '查看开发文档',
    'plugins.installing': '正在安装...',
    'plugins.uninstalling': '正在卸载...',
    'plugins.enabling': '正在启用...',
    'plugins.disabling': '正在禁用...',
    'plugins.installSuccess': '插件安装成功',
    'plugins.installError': '插件安装失败',
    'plugins.uninstallSuccess': '插件卸载成功',
    'plugins.uninstallError': '插件卸载失败',
    'plugins.enableSuccess': '插件已启用',
    'plugins.disableSuccess': '插件已禁用',
    'plugins.uninstallConfirm': '确定要卸载 "{name}" 插件吗？',
    'plugins.noPlugins': '暂无插件',
    'plugins.noPluginsDesc': '您还没有安装任何插件',
    'plugins.marketplaceEmpty': '插件市场暂无可用插件',
  },
  'zh-TW': {
    'app.title': '知枢',
    'common.confirm': '確定',
    'common.cancel': '取消',
    'common.save': '保存',
    'common.delete': '刪除',
    'common.close': '關閉',
    
    'sidebar.newChat': '新對話',
    'sidebar.noConversations': '暫無對話記錄',
    'sidebar.settings': '設置',
    'sidebar.logout': '退出登錄',
    
    'chat.inputPlaceholder': '發消息或輸入 / 選擇技能',
    'chat.send': '發送',
    'chat.stop': '終止',
    'chat.greeting.morning': '早上好',
    'chat.greeting.noon': '中午好',
    'chat.greeting.afternoon': '下午好',
    'chat.greeting.evening': '晚上好',
    'chat.greeting.night': '夜深了',
    
    'settings.title': '系統設置',
    'settings.general': '通用設置',
    'settings.account': '賬號管理',
    'settings.permissions': '權限管理',
    'settings.modelManagement': '模型管理',
    'settings.data': '數據管理',
    'settings.terms': '服務協議',
    'settings.theme': '主題',
    'settings.themeColor': '主題色',
    'settings.theme.light': '淺色',
    'settings.theme.dark': '深色',
    'settings.theme.system': '跟隨系統',
    'settings.language': '語言',
    'settings.language.auto': '跟隨系統',
    'settings.language.zhCN': '簡體中文',
    'settings.language.zhTW': '繁體中文',
    'settings.language.en': 'English',
    'settings.exportData': '導出數據',
    'settings.clearData': '清除所有數據',
    'settings.clearDataConfirm': '確定要清除所有數據嗎？此操作不可恢復！',
    'settings.dataCleared': '數據已清除',

    // 工作台
    'workbench.title': '工作台',
    'workbench.description': '管理和配置您的 AI 智能體',
    'workbench.createAgent': '創建智能體',
    'workbench.totalAgents': '智能體總數',
    'workbench.activeAgents': '活躍智能體',
    'workbench.totalConversations': '對話總數',
    'workbench.todayCalls': '今日調用',
    'workbench.myAgents': '我的智能體',
    'workbench.active': '活躍',
    'workbench.inactive': '未激活',
    'workbench.noDescription': '暫無描述',
    'workbench.uses': '次使用',
    'workbench.noAgents': '暫無智能體',
    'workbench.noAgentsDesc': '您還沒有創建任何智能體，點擊下方按鈕開始創建',
    'workbench.createFirstAgent': '創建第一個智能體',

    // 插件管理
    'plugins.title': '插件管理',
    'plugins.description': '管理和配置系統插件，擴展平台功能',
    'plugins.searchPlaceholder': '搜索插件...',
    'plugins.install': '安裝插件',
    'plugins.installed': '已安裝',
    'plugins.enabled': '已啟用',
    'plugins.disabled': '已禁用',
    'plugins.enable': '啟用',
    'plugins.disable': '禁用',
    'plugins.config': '配置',
    'plugins.uninstall': '卸載',
    'plugins.version': '版本',
    'plugins.tabInstalled': '已安裝',
    'plugins.tabMarketplace': '插件市場',
    'plugins.tabDeveloper': '開發者',
    'plugins.createPlugin': '創建插件',
    'plugins.createPluginDesc': '使用插件開發工具創建自定義插件',
    'plugins.create': '創建',
    'plugins.pluginDevGuide': '插件開發指南',
    'plugins.devGuide1': '定義插件元數據和配置',
    'plugins.devGuide2': '實現插件核心功能',
    'plugins.devGuide3': '測試和發布插件',
    'plugins.viewDocs': '查看開發文檔',
    'plugins.installing': '正在安裝...',
    'plugins.uninstalling': '正在卸載...',
    'plugins.enabling': '正在啟用...',
    'plugins.disabling': '正在禁用...',
    'plugins.installSuccess': '插件安裝成功',
    'plugins.installError': '插件安裝失敗',
    'plugins.uninstallSuccess': '插件卸載成功',
    'plugins.uninstallError': '插件卸載失敗',
    'plugins.enableSuccess': '插件已啟用',
    'plugins.disableSuccess': '插件已禁用',
    'plugins.uninstallConfirm': '確定要卸載 "{name}" 插件嗎？',
    'plugins.noPlugins': '暫無插件',
    'plugins.noPluginsDesc': '您還沒有安裝任何插件',
    'plugins.marketplaceEmpty': '插件市場暫無可用插件',
  },
  'en': {
    'app.title': 'Zhishu',
    'nav.chat': 'Chat',
    'nav.workbench': 'Workbench',
    'nav.agentBuilder': 'Agent Builder',
    'nav.workflow': 'Workflow',
    'nav.plugins': 'Plugins',
    'nav.knowledge': 'Knowledge Base',
    'nav.config': 'Settings',
    'common.confirm': 'Confirm',
    'common.cancel': 'Cancel',
    'common.save': 'Save',
    'common.delete': 'Delete',
    'common.close': 'Close',
    'common.edit': 'Edit',
    'common.enable': 'Enable',
    'common.noDescription': 'No description',
    'common.custom': 'Custom',
    'common.networkError': 'Network error',
    'common.error': 'Error: {message}',
    
    'sidebar.newChat': 'New Chat',
    'sidebar.noConversations': 'No conversations yet',
    'sidebar.settings': 'Settings',
    'sidebar.logout': 'Logout',
    'sidebar.openConfig': 'Open settings',
    'sidebar.collapseSidebar': 'Collapse sidebar',
    'sidebar.startNewChat': 'Start a new chat...',
    'sidebar.deleteConversation': 'Delete chat',
    'sidebar.deleteConversationConfirm': 'Delete this chat?',
    'sidebar.logoutConfirm': 'Log out now?',

    'time.justNow': 'Just now',
    'time.minutesAgo': '{count}m ago',
    'time.hoursAgo': '{count}h ago',
    'time.daysAgo': '{count}d ago',
    
    'chat.inputPlaceholder': 'Send a message or type / to select skills',
    'chat.send': 'Send',
    'chat.stop': 'Stop',
    'chat.stopConversation': 'Stop conversation',
    'chat.greeting.morning': 'Good morning',
    'chat.greeting.noon': 'Good noon',
    'chat.greeting.afternoon': 'Good afternoon',
    'chat.greeting.evening': 'Good evening',
    'chat.greeting.night': 'Good night',
    'chat.openSidebar': 'Open sidebar',
    'chat.newChat': 'New chat',
    'chat.copy': 'Copy',
    'chat.copied': 'Copied',
    'chat.copyFailed': 'Failed',
    'chat.fileSelected': '📎 Selected file: {name}',
    'chat.thinking': 'Thinking...',
    'chat.thoughtComplete': 'Thought ({seconds}s)',
    'chat.stopped': 'Conversation stopped',
    'chat.failed': 'Chat failed: {message}',
    'chat.streamFailed': 'Streaming request failed: {message}',
    'chat.uploadDoc': 'Upload document',
    'chat.noModelsAvailable': 'No models available',
    'chat.switchModel': 'Switch model',
    'chat.noModel': 'No model',
    'chat.selectModel': 'Select model',
    'chat.deepThink': 'Deep Think',
    'chat.deepThinkOn': 'Deep Think enabled',
    'chat.deepThinkOff': 'Enable Deep Think',

    'doc.process.action': 'Process document',
    'doc.process.start': 'Processing document...',
    'doc.process.done': 'Done!',
    'doc.process.replacedCount': 'Replaced {count} items',
    'doc.process.variables': 'Variables: {list}',
    'doc.process.failed': 'Processing failed: {message}',
    'doc.analyze.action': 'AI analysis',
    'doc.analyze.start': 'Analyzing with AI...',

    'kb.label': 'Knowledge Base',
    'kb.title': 'KB Q&A',
    'kb.selectedCount': '{count} selected',
    'kb.emptyHint': 'No knowledge bases. Create one in “Knowledge Base” first.',
    'kb.topK': 'Top K',
    'kb.maxChunks': 'Max chunks',
    'kb.hybrid': 'Hybrid retrieval (vector + keyword)',
    'kb.tipOn': 'KB Q&A enabled',
    'kb.tipOff': 'KB Q&A disabled',

    'settings.title': 'System Settings',
    'settings.general': 'General',
    'settings.account': 'Account',
    'settings.permissions': 'Permissions',
    'settings.modelManagement': 'Model Management',
    'settings.data': 'Data Management',
    'settings.terms': 'Terms of Service',
    'settings.theme': 'Theme',
    'settings.themeColor': 'Accent Color',
    'settings.theme.light': 'Light',
    'settings.theme.dark': 'Dark',
    'settings.theme.system': 'System',
    'settings.language': 'Language',
    'settings.language.auto': 'System',
    'settings.language.zhCN': '简体中文',
    'settings.language.zhTW': '繁體中文',
    'settings.language.en': 'English',
    'settings.exportData': 'Export Data',
    'settings.clearData': 'Clear All Data',
    'settings.clearDataConfirm': 'Are you sure you want to clear all data? This action cannot be undone!',
    'settings.dataCleared': 'Data cleared',

    // Workbench
    'workbench.title': 'Workbench',
    'workbench.description': 'Manage and configure your AI agents',
    'workbench.createAgent': 'Create Agent',
    'workbench.totalAgents': 'Total Agents',
    'workbench.activeAgents': 'Active Agents',
    'workbench.totalConversations': 'Total Conversations',
    'workbench.todayCalls': 'Today Calls',
    'workbench.myAgents': 'My Agents',
    'workbench.active': 'Active',
    'workbench.inactive': 'Inactive',
    'workbench.noDescription': 'No description',
    'workbench.uses': 'uses',
    'workbench.noAgents': 'No Agents',
    'workbench.noAgentsDesc': 'You haven\'t created any agents yet, click the button below to start',
    'workbench.createFirstAgent': 'Create First Agent',
    'workbench.startChat': 'Start chat',

    'workflow.zoomIn': 'Zoom in',
    'workflow.zoomOut': 'Zoom out',
    'workflow.autoLayout': 'Auto layout',
    'workflow.clearCanvas': 'Clear canvas',

    // Plugin Management
    'plugins.title': 'Plugin Management',
    'plugins.description': 'Manage and configure system plugins to extend platform functionality',
    'plugins.searchPlaceholder': 'Search plugins...',
    'plugins.install': 'Install Plugin',
    'plugins.installed': 'Installed',
    'plugins.enabled': 'Enabled',
    'plugins.disabled': 'Disabled',
    'plugins.enable': 'Enable',
    'plugins.disable': 'Disable',
    'plugins.config': 'Config',
    'plugins.uninstall': 'Uninstall',
    'plugins.version': 'Version',
    'plugins.tabInstalled': 'Installed',
    'plugins.tabMarketplace': 'Marketplace',
    'plugins.tabDeveloper': 'Developer',
    'plugins.createPlugin': 'Create Plugin',
    'plugins.createPluginDesc': 'Use plugin development tools to create custom plugins',
    'plugins.create': 'Create',
    'plugins.pluginDevGuide': 'Plugin Development Guide',
    'plugins.devGuide1': 'Define plugin metadata and configuration',
    'plugins.devGuide2': 'Implement plugin core functionality',
    'plugins.devGuide3': 'Test and publish plugins',
    'plugins.viewDocs': 'View Documentation',
    'plugins.installing': 'Installing...',
    'plugins.uninstalling': 'Uninstalling...',
    'plugins.enabling': 'Enabling...',
    'plugins.disabling': 'Disabling...',
    'plugins.installSuccess': 'Plugin installed successfully',
    'plugins.installError': 'Failed to install plugin',
    'plugins.uninstallSuccess': 'Plugin uninstalled successfully',
    'plugins.uninstallError': 'Failed to uninstall plugin',
    'plugins.enableSuccess': 'Plugin enabled',
    'plugins.disableSuccess': 'Plugin disabled',
    'plugins.uninstallConfirm': 'Are you sure you want to uninstall the "{name}" plugin?',
    'plugins.noPlugins': 'No plugins',
    'plugins.noPluginsDesc': 'You haven\'t installed any plugins yet',
    'plugins.marketplaceEmpty': 'No plugins available in marketplace',

    // Chinese-key fallbacks (for pages not yet keyed)
    '账号信息': 'Account info',
    '用户名': 'Username',
    '未设置': 'Not set',
    '超级管理员': 'Super admin',
    '管理员': 'Admin',
    '普通用户': 'User',
    '密码': 'Password',
    '隐藏提示': 'Hide hint',
    '显示提示': 'Show hint',
    '权限管理': 'Permissions',
    '搜索用户名...': 'Search username...',
    '加载中...': 'Loading...',
    '刷新': 'Refresh',
    '正在加载用户列表...': 'Loading users...',
    '暂无用户': 'No users',
    '设为管理员': 'Grant admin',
    '取消管理员': 'Revoke admin',
    '取消超级管理员': 'Revoke super admin',
    '模型分配标题': '{username} - Model allocation',
    '授权失败，请稍后重试': 'Authorization failed. Please try again later.',
    '取消失败，请稍后重试': 'Operation failed. Please try again later.',
    '操作失败，请稍后重试': 'Operation failed. Please try again later.',

    '模型与 API': 'Models & API',
    '智能体': 'Agents',
    '用量统计': 'Usage',
    '用户权限': 'User permissions',
    '厂商与 API 配置': 'Provider & API configuration',
    '选择厂商后配置该厂商的模型，同时可选择已创建的 AI 配置。': 'Configure provider models and switch among created API configs.',
    '刷新中…': 'Refreshing…',
    '已创建 AI': 'Created configs',
    '配置数量': '{count} items',
    '正在加载配置…': 'Loading configs…',
    '暂无该厂商配置，右侧创建一个即可。': 'No configs yet. Create one on the right.',
    '当前启用': 'Active',
    '已启用': 'Enabled',
    '应用': 'Apply',
    '切换启用状态': 'Toggle active',
    '编辑': 'Edit',
    '删除': 'Delete',
    '编辑配置': 'Edit config',
    '创建配置': 'Create config',
    '名称': 'Name',
    '例如：我的 DeepSeek 配置': 'e.g. My DeepSeek config',
    '模型标识': 'Model ID',
    '保存失败：浏览器本地存储不可用或空间不足': 'Save failed: local storage unavailable or full',
    '操作失败: {message}': 'Operation failed: {message}',
    '删除失败: {message}': 'Delete failed: {message}',
    '请填写 API Key': 'Please enter API Key',
    '保存失败: {message}': 'Save failed: {message}',
    '未知错误': 'Unknown error',

    '返回': 'Back',
    '知识库': 'Knowledge Base',
    '免费存储 1GB，已使用 {percent}%': 'Free 1GB, used {percent}%',
    '创建知识库': 'Create knowledge base',
    '暂无知识库': 'No knowledge base',
    '创建知识库后，可以上传文档进行管理': 'Create a knowledge base to upload and manage documents',
    '暂无描述': 'No description',
    '输入知识库名称': 'Enter knowledge base name',
    '描述': 'Description',
    '输入描述（可选）': 'Enter description (optional)',
    '知识库创建成功': 'Knowledge base created',
    '创建失败: {message}': 'Create failed: {message}',
    '确定要删除这个知识库吗？所有文档也会被删除。': 'Delete this knowledge base (all documents will be deleted)?',
    '删除失败: {message}': 'Delete failed: {message}',
    '加载文档超时/已取消，请稍后重试': 'Loading timed out/canceled. Please try again.',
    '加载文档失败: {message}': 'Failed to load documents: {message}',
    '仅支持 .docx 格式的文档': 'Only .docx files are supported',
    '正在上传文档，请稍候...': 'Uploading document...',
    '文档「{name}」上传成功！': 'Uploaded “{name}”',
    '上传超时，文档可能较大或网络较慢。文档可能仍在后台处理中，请稍后刷新查看。': 'Upload timed out. The document may still be processing; please refresh later.',
    '上传失败: {message}': 'Upload failed: {message}',
    '确定要删除这个文档吗？': 'Delete this document?',
    '文档「{name}」下载成功': 'Downloaded “{name}”',
    '下载文档失败: {message}': 'Download failed: {message}',

    '保存失败，请重试': 'Save failed. Please retry.',
    '重试': 'Retry',
    '总Tokens': 'Total tokens',
    '输入': 'Input',
    '输出': 'Output',
    '最近7天': 'Last 7 days',
    '最近30天': 'Last 30 days',
    '最近90天': 'Last 90 days'
  }
}

const interpolate = (text, params) => {
  if (!params || typeof text !== 'string') return text
  return text.replace(/\{(\w+)\}/g, (_, key) => {
    const value = params[key]
    return value === undefined || value === null ? `{${key}}` : String(value)
  })
}

// 获取浏览器语言
const getBrowserLanguage = () => {
  const lang = navigator.language || navigator.userLanguage
  if (lang.startsWith('zh')) {
    if (lang.includes('TW') || lang.includes('HK')) {
      return 'zh-TW'
    }
    return 'zh-CN'
  }
  if (lang.startsWith('en')) {
    return 'en'
  }
  return 'zh-CN' // 默认简体中文
}

// 获取实际使用的语言
const getActualLanguage = () => {
  if (currentLanguage.value === 'auto') {
    return getBrowserLanguage()
  }
  return currentLanguage.value
}

const applyLanguageToDocument = () => {
  if (typeof document === 'undefined') return
  const lang = getActualLanguage()
  document.documentElement.lang = lang
}

// 翻译函数（响应式）
const createTranslator = () => {
  return (key, params) => {
    // 触发响应式更新
    updateTrigger.value
    const lang = getActualLanguage()
    const template = translations[lang]?.[key] || translations['zh-CN'][key] || key
    return interpolate(template, params)
  }
}

export const useLanguage = () => {
  const setLanguage = (lang) => {
    currentLanguage.value = lang
    localStorage.setItem('language', lang)
    // 触发所有组件更新
    updateTrigger.value++
    applyLanguageToDocument()
    console.log('语言已切换:', lang, '实际语言:', getActualLanguage())
  }

  // 创建响应式翻译函数
  const t = createTranslator()

  // 初始化时同步到 DOM
  applyLanguageToDocument()

  return {
    currentLanguage,
    setLanguage,
    t,
    getActualLanguage
  }
}
