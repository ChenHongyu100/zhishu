<template>
  <div class="chat-container" :class="{ 'empty-chat': messages.length === 0 }">
    <!-- 侧边栏控制按钮组 -->
    <div v-if="!showSidebar" class="floating-buttons">
      <button @click="$emit('toggle-sidebar')" class="floating-btn sidebar-btn" :title="t('chat.openSidebar')">
        <svg viewBox="0 0 24 24" fill="none">
          <path d="M4 6h16M4 12h16M4 18h16" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>
        </svg>
      </button>
      <button @click="handleNewChat" class="floating-btn new-chat-btn" :title="t('chat.newChat')">
        <svg viewBox="0 0 24 24" fill="none">
          <rect x="3" y="3" width="18" height="18" rx="3" stroke="currentColor" stroke-width="2"/>
          <path d="M9 15l1.5-4.5L15 9l-1.5 4.5L9 15z" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/>
          <path d="M10.5 10.5l3 3" stroke="currentColor" stroke-width="1.5" stroke-linecap="round"/>
        </svg>
      </button>
    </div>

    <!-- Toast提示 -->
    <Toast 
      :message="toastMessage"
      :type="toastType"
      :show="toastVisible"
      @close="toastVisible = false"
    />
    
    <!-- 消息区域 -->
    <div class="messages-area" ref="messagesArea" @scroll="handleScroll" v-if="messages.length > 0">
        <!-- 滚动到底部按钮 -->
        <transition name="fade">
          <button v-if="showScrollButton && messages.length > 0" @click="scrollToBottom" class="scroll-to-bottom">
            <svg viewBox="0 0 24 24" fill="none">
              <path d="M12 5v14m0 0l7-7m-7 7l-7-7" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </button>
        </transition>
        
      <!-- 空状态不显示欢迎信息，因为已经在顶部显示问候语 -->

        <div v-for="(msg, index) in messages" :key="index" class="message" :class="msg.type">
          <div class="message-avatar">
            <div class="avatar" :class="msg.type">
              <!-- 用户头像 -->
              <svg v-if="msg.type === 'user'" viewBox="0 0 24 24" fill="none">
                <circle cx="12" cy="12" r="10" fill="var(--user-message-bg)"/>
                <circle cx="12" cy="9" r="3" fill="var(--accent-color)"/>
                <path d="M6 19c0-3 2.5-5 6-5s6 2 6 5" stroke="var(--accent-color)" stroke-width="2" stroke-linecap="round" fill="none"/>
              </svg>
              <!-- AI头像 - 智谱 -->
              <svg v-else-if="msg.modelIcon === 'zhipu'" viewBox="0 0 100 100" fill="none" class="ai-avatar-icon">
                <circle cx="50" cy="15" r="3" fill="#1E90FF"/>
                <circle cx="30" cy="25" r="8" fill="#1E90FF"/>
                <circle cx="70" cy="25" r="8" fill="#1E90FF"/>
                <circle cx="18" cy="45" r="5" fill="#1E90FF"/>
                <circle cx="82" cy="45" r="5" fill="#1E90FF"/>
                <circle cx="50" cy="35" r="10" fill="#1E90FF"/>
                <circle cx="28" cy="60" r="10" fill="#1E90FF"/>
                <circle cx="72" cy="60" r="10" fill="#1E90FF"/>
                <circle cx="50" cy="75" r="12" fill="#1E90FF"/>
                <circle cx="35" cy="85" r="8" fill="#1E90FF"/>
                <circle cx="65" cy="85" r="8" fill="#1E90FF"/>
                <circle cx="12" cy="70" r="6" fill="#1E90FF"/>
                <circle cx="88" cy="70" r="6" fill="#1E90FF"/>
                <circle cx="50" cy="95" r="3" fill="#1E90FF"/>
                <circle cx="8" cy="35" r="3" fill="#1E90FF"/>
                <circle cx="92" cy="35" r="3" fill="#1E90FF"/>
                <path d="M50 35 Q40 50 28 60 Q35 70 50 75 Q65 70 72 60 Q60 50 50 35" fill="#1E90FF" opacity="0.8"/>
              </svg>
              <!-- AI头像 - 讯飞星火 -->
              <svg v-else-if="msg.modelIcon === 'xfyun'" viewBox="0 0 100 100" fill="none" class="ai-avatar-icon">
                <path d="M30 85 Q25 70 25 55 Q25 35 35 25 Q40 20 45 25 Q42 35 42 45 Q42 55 38 65 Q35 72 30 85 Z" fill="#40E0D0"/>
                <path d="M50 90 Q45 75 45 60 Q45 40 55 28 Q60 22 65 28 Q62 40 62 52 Q62 65 58 78 Q55 85 50 90 Z" fill="#4169E1"/>
                <path d="M70 75 Q68 65 68 55 Q68 40 75 30 Q78 25 82 30 Q80 40 80 50 Q80 58 77 65 Q75 70 70 75 Z" fill="#FF3333"/>
                <path d="M48 70 Q46 62 46 54 Q46 45 50 40 Q52 38 54 40 Q52 46 52 54 Q52 62 50 68 Q49 70 48 70 Z" fill="white" opacity="0.6"/>
              </svg>
              <!-- AI头像 - Moonshot -->
              <svg v-else-if="msg.modelIcon === 'moonshot'" viewBox="0 0 100 100" fill="none" class="ai-avatar-icon">
                <rect width="100" height="100" fill="#000000"/>
                <rect x="23" y="25" width="11" height="53" fill="#FFFFFF"/>
                <path d="M34 45 L55 25 L66 25 L66 35 L45 55 Z" fill="#FFFFFF"/>
                <path d="M45 55 L66 78 L66 88 L55 88 L34 65 Z" fill="#FFFFFF"/>
                <circle cx="72" cy="30" r="7" fill="#4A7FFF"/>
	              </svg>
	              <!-- AI头像 - DeepSeek -->
	              <svg v-else-if="msg.modelIcon === 'deepseek'" viewBox="0 0 56.1898 41.3594" fill="none" class="ai-avatar-icon">
	                <path d="M55.6128 3.47119C55.0175 3.17944 54.7611 3.73535 54.413 4.01782C54.2939 4.10889 54.1932 4.22729 54.0924 4.33667C53.2223 5.26587 52.2057 5.87646 50.8776 5.80347C48.9359 5.69409 47.2781 6.30469 45.8126 7.78979C45.5012 5.9585 44.4663 4.86499 42.8909 4.16357C42.0667 3.79907 41.2332 3.43457 40.6561 2.64185C40.2532 2.07715 40.1432 1.44849 39.9418 0.828857C39.8135 0.455322 39.6853 0.0725098 39.2548 0.00878906C38.7877 -0.0639648 38.6045 0.327637 38.4213 0.655762C37.6886 1.99512 37.4047 3.47119 37.4321 4.96533C37.4962 8.32739 38.9159 11.0059 41.7369 12.9102C42.0575 13.1289 42.1399 13.3474 42.0392 13.6665C41.8468 14.3225 41.6178 14.9602 41.4164 15.6162C41.2881 16.0354 41.0957 16.1265 40.647 15.9441C39.0991 15.2974 37.7618 14.3406 36.5803 13.1836C34.5745 11.2429 32.761 9.10181 30.4988 7.42529C29.9675 7.03345 29.4363 6.66919 28.8867 6.32275C26.5786 4.08154 29.189 2.24097 29.7935 2.02246C30.4254 1.79468 30.0133 1.01099 27.9708 1.02026C25.9283 1.0293 24.0599 1.71265 21.6786 2.62378C21.3306 2.7605 20.9641 2.8606 20.5886 2.94263C18.4271 2.53271 16.1831 2.44141 13.8384 2.70581C9.42371 3.19775 5.89758 5.28418 3.30554 8.84668C0.191406 13.1289 -0.54126 17.9941 0.356323 23.0691C1.29968 28.4172 4.02905 32.8452 8.22388 36.3076C12.5745 39.8972 17.5845 41.6558 23.2997 41.3186C26.771 41.1182 30.6361 40.6536 34.9958 36.9636C36.0948 37.5103 37.2489 37.7288 39.1632 37.8928C40.6378 38.0295 42.0575 37.8201 43.1565 37.5923C44.8784 37.2278 44.7594 35.6333 44.1366 35.3418C39.09 32.9912 40.1981 33.9478 39.1907 33.1733C41.7552 30.1394 45.6204 26.9868 47.1316 16.7732C47.2506 15.9624 47.1499 15.4521 47.1316 14.7961C47.1224 14.3953 47.214 14.2405 47.672 14.1948C48.9359 14.0491 50.1632 13.7029 51.2898 13.0833C54.5596 11.2976 55.8784 8.36377 56.1898 4.84692C56.2357 4.30933 56.1807 3.75342 55.6128 3.47119ZM27.119 35.123C22.2281 31.2783 19.856 30.0117 18.8759 30.0664C17.96 30.1211 18.1249 31.1689 18.3263 31.8523C18.537 32.5264 18.8118 32.9912 19.1964 33.5833C19.462 33.9751 19.6453 34.5581 18.9309 34.9956C17.3555 35.9705 14.6169 34.6675 14.4886 34.6038C11.3014 32.7268 8.63611 30.2485 6.75842 26.8594C4.94495 23.5974 3.89172 20.0989 3.71765 16.3633C3.67188 15.4614 3.9375 15.1423 4.83508 14.9785C6.0166 14.7598 7.23474 14.7141 8.41626 14.8872C13.408 15.6162 17.6577 17.8484 21.2206 21.3835C23.2539 23.397 24.7926 25.8025 26.3772 28.1531C28.0624 30.6494 29.8759 33.0276 32.184 34.9773C32.9991 35.6606 33.6494 36.1799 34.2722 36.5627C32.3947 36.7722 29.2622 36.8179 27.119 35.123ZM29.4637 20.0442C29.4637 19.6433 29.7843 19.3245 30.1874 19.3245C30.2789 19.3245 30.3613 19.3425 30.4346 19.3699C30.5354 19.4065 30.627 19.4612 30.7002 19.543C30.8285 19.6707 30.9017 19.8528 30.9017 20.0442C30.9017 20.4451 30.5812 20.7639 30.1782 20.7639C29.7751 20.7639 29.4637 20.4451 29.4637 20.0442ZM36.7452 23.7798C36.2781 23.9712 35.811 24.135 35.3622 24.1533C34.6661 24.1897 33.9059 23.9072 33.4938 23.561C32.8527 23.0234 32.3947 22.7229 32.2023 21.7844C32.1199 21.3835 32.1656 20.7639 32.239 20.4087C32.4038 19.6433 32.2206 19.1514 31.6803 18.7048C31.2406 18.3403 30.6819 18.2402 30.0682 18.2402C29.8392 18.2402 29.6287 18.1399 29.4729 18.0579C29.2164 17.9304 29.0059 17.6116 29.2073 17.2197C29.2714 17.0923 29.5829 16.7825 29.6561 16.7278C30.4896 16.2539 31.4513 16.4089 32.3397 16.7642C33.1641 17.1013 33.7869 17.7209 34.6844 18.5955C35.6003 19.6523 35.7651 19.9441 36.2872 20.7366C36.6995 21.3562 37.075 21.9939 37.3314 22.7229C37.4871 23.1785 37.2856 23.552 36.7452 23.7798Z" fill="#4D6BFE"/>
	              </svg>
              <!-- AI头像 - SiliconFlow 硅基流动 (官方 logo from LobeHub lobe-icons) -->
              <svg v-else-if="msg.modelIcon === 'siliconflow'" viewBox="0 0 100 100" fill="none" class="ai-avatar-icon">
	              <g transform="scale(4.1667) translate(0, 0)">
	                <path d="M22.956 6.521H12.522c-.577 0-1.044.468-1.044 1.044v3.13c0 .577-.466 1.044-1.043 1.044H1.044c-.577 0-1.044.467-1.044 1.044v4.174C0 17.533.467 18 1.044 18h10.434c.577 0 1.044-.467 1.044-1.043v-3.13c0-.578.466-1.044 1.043-1.044h9.391c.577 0 1.044-.467 1.044-1.044V7.565c0-.576-.467-1.044-1.044-1.044z" fill="#6E29F6"/>
	              </g>
	            </svg>
              <!-- AI头像 - OpenRouter -->
              <svg v-else-if="msg.modelIcon === 'openrouter' || msg.modelIcon === '🌐'" viewBox="0 0 100 100" fill="none" class="ai-avatar-icon">
                <defs>
                  <linearGradient id="orGradient2" x1="0%" y1="0%" x2="100%" y2="100%">
                    <stop offset="0%" style="stop-color:#3B82F6;stop-opacity:1" />
                    <stop offset="100%" style="stop-color:#8B5CF6;stop-opacity:1" />
                  </linearGradient>
                </defs>
                <rect width="100" height="100" fill="url(#orGradient2)" rx="20"/>
                <circle cx="50" cy="50" r="30" stroke="white" stroke-width="3" fill="none"/>
                <ellipse cx="50" cy="50" rx="12" ry="30" stroke="white" stroke-width="2.5" fill="none"/>
                <line x1="20" y1="50" x2="80" y2="50" stroke="white" stroke-width="2.5"/>
                <line x1="50" y1="20" x2="50" y2="80" stroke="white" stroke-width="2.5"/>
                <path d="M 35 30 Q 50 35 65 30" stroke="white" stroke-width="2" fill="none"/>
                <path d="M 35 70 Q 50 65 65 70" stroke="white" stroke-width="2" fill="none"/>
              </svg>
              <!-- AI头像 - 自定义模型 -->
              <svg v-else-if="msg.modelIcon === 'custom'" viewBox="0 0 100 100" fill="none" class="ai-avatar-icon">
                <defs>
                  <linearGradient id="customGradient2" x1="0%" y1="0%" x2="100%" y2="100%">
                    <stop offset="0%" style="stop-color:#10B981;stop-opacity:1" />
                    <stop offset="100%" style="stop-color:#059669;stop-opacity:1" />
                  </linearGradient>
                </defs>
                <rect width="100" height="100" fill="url(#customGradient2)" rx="20"/>
                <path d="M30 35 L50 25 L70 35 L70 65 L50 75 L30 65 Z" stroke="white" stroke-width="3" fill="none"/>
                <path d="M50 25 L50 75" stroke="white" stroke-width="2"/>
                <path d="M30 35 L70 65" stroke="white" stroke-width="2"/>
                <path d="M70 35 L30 65" stroke="white" stroke-width="2"/>
                <circle cx="50" cy="50" r="8" fill="white"/>
              </svg>
              <!-- AI头像 - 默认 -->
              <svg v-else viewBox="0 0 24 24" fill="none">
                <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm0 18c-4.41 0-8-3.59-8-8s3.59-8 8-8 8 3.59 8 8-3.59 8-8 8z" fill="currentColor"/>
                <circle cx="12" cy="12" r="3" fill="currentColor"/>
              </svg>
            </div>
          </div>
          <div class="message-content">
            <div
              v-if="msg.type === 'assistant' && msg.isStreaming && !msg.text"
              class="message-text"
            >
              <div class="assistant-loading" role="status" aria-live="polite">
                <span class="assistant-loading-spinner">
                  <LoadingSpinner />
                </span>
                <span class="assistant-loading-text">{{ t('chat.thinking') }}</span>
              </div>
            </div>
            <div v-else class="message-text" v-html="msg.text"></div>
            <div class="message-time">{{ msg.time }}</div>
          </div>
        </div>

        <div v-if="isProcessing && streamingMessageIndex === -1" class="message assistant">
          <div class="message-avatar">
            <div class="avatar assistant">
              <!-- AI头像 - 智谱 -->
              <svg v-if="currentModel.icon === 'zhipu'" viewBox="0 0 100 100" fill="none" class="ai-avatar-icon">
                <circle cx="50" cy="15" r="3" fill="#1E90FF"/>
                <circle cx="30" cy="25" r="8" fill="#1E90FF"/>
                <circle cx="70" cy="25" r="8" fill="#1E90FF"/>
                <circle cx="18" cy="45" r="5" fill="#1E90FF"/>
                <circle cx="82" cy="45" r="5" fill="#1E90FF"/>
                <circle cx="50" cy="35" r="10" fill="#1E90FF"/>
                <circle cx="28" cy="60" r="10" fill="#1E90FF"/>
                <circle cx="72" cy="60" r="10" fill="#1E90FF"/>
                <circle cx="50" cy="75" r="12" fill="#1E90FF"/>
                <circle cx="35" cy="85" r="8" fill="#1E90FF"/>
                <circle cx="65" cy="85" r="8" fill="#1E90FF"/>
                <circle cx="12" cy="70" r="6" fill="#1E90FF"/>
                <circle cx="88" cy="70" r="6" fill="#1E90FF"/>
                <circle cx="50" cy="95" r="3" fill="#1E90FF"/>
                <circle cx="8" cy="35" r="3" fill="#1E90FF"/>
                <circle cx="92" cy="35" r="3" fill="#1E90FF"/>
                <path d="M50 35 Q40 50 28 60 Q35 70 50 75 Q65 70 72 60 Q60 50 50 35" fill="#1E90FF" opacity="0.8"/>
              </svg>
              <!-- AI头像 - 讯飞星火 -->
              <svg v-else-if="currentModel.icon === 'xfyun'" viewBox="0 0 100 100" fill="none" class="ai-avatar-icon">
                <path d="M30 85 Q25 70 25 55 Q25 35 35 25 Q40 20 45 25 Q42 35 42 45 Q42 55 38 65 Q35 72 30 85 Z" fill="#40E0D0"/>
                <path d="M50 90 Q45 75 45 60 Q45 40 55 28 Q60 22 65 28 Q62 40 62 52 Q62 65 58 78 Q55 85 50 90 Z" fill="#4169E1"/>
                <path d="M70 75 Q68 65 68 55 Q68 40 75 30 Q78 25 82 30 Q80 40 80 50 Q80 58 77 65 Q75 70 70 75 Z" fill="#FF3333"/>
                <path d="M48 70 Q46 62 46 54 Q46 45 50 40 Q52 38 54 40 Q52 46 52 54 Q52 62 50 68 Q49 70 48 70 Z" fill="white" opacity="0.6"/>
              </svg>
              <!-- AI头像 - Moonshot -->
              <svg v-else-if="currentModel.icon === 'moonshot'" viewBox="0 0 100 100" fill="none" class="ai-avatar-icon">
                <rect width="100" height="100" fill="#000000"/>
                <rect x="23" y="25" width="11" height="53" fill="#FFFFFF"/>
                <path d="M34 45 L55 25 L66 25 L66 35 L45 55 Z" fill="#FFFFFF"/>
                <path d="M45 55 L66 78 L66 88 L55 88 L34 65 Z" fill="#FFFFFF"/>
                <circle cx="72" cy="30" r="7" fill="#4A7FFF"/>
	              </svg>
	              <!-- AI头像 - DeepSeek -->
	              <svg v-else-if="currentModel.icon === 'deepseek'" viewBox="0 0 56.1898 41.3594" fill="none" class="ai-avatar-icon">
	                <path d="M55.6128 3.47119C55.0175 3.17944 54.7611 3.73535 54.413 4.01782C54.2939 4.10889 54.1932 4.22729 54.0924 4.33667C53.2223 5.26587 52.2057 5.87646 50.8776 5.80347C48.9359 5.69409 47.2781 6.30469 45.8126 7.78979C45.5012 5.9585 44.4663 4.86499 42.8909 4.16357C42.0667 3.79907 41.2332 3.43457 40.6561 2.64185C40.2532 2.07715 40.1432 1.44849 39.9418 0.828857C39.8135 0.455322 39.6853 0.0725098 39.2548 0.00878906C38.7877 -0.0639648 38.6045 0.327637 38.4213 0.655762C37.6886 1.99512 37.4047 3.47119 37.4321 4.96533C37.4962 8.32739 38.9159 11.0059 41.7369 12.9102C42.0575 13.1289 42.1399 13.3474 42.0392 13.6665C41.8468 14.3225 41.6178 14.9602 41.4164 15.6162C41.2881 16.0354 41.0957 16.1265 40.647 15.9441C39.0991 15.2974 37.7618 14.3406 36.5803 13.1836C34.5745 11.2429 32.761 9.10181 30.4988 7.42529C29.9675 7.03345 29.4363 6.66919 28.8867 6.32275C26.5786 4.08154 29.189 2.24097 29.7935 2.02246C30.4254 1.79468 30.0133 1.01099 27.9708 1.02026C25.9283 1.0293 24.0599 1.71265 21.6786 2.62378C21.3306 2.7605 20.9641 2.8606 20.5886 2.94263C18.4271 2.53271 16.1831 2.44141 13.8384 2.70581C9.42371 3.19775 5.89758 5.28418 3.30554 8.84668C0.191406 13.1289 -0.54126 17.9941 0.356323 23.0691C1.29968 28.4172 4.02905 32.8452 8.22388 36.3076C12.5745 39.8972 17.5845 41.6558 23.2997 41.3186C26.771 41.1182 30.6361 40.6536 34.9958 36.9636C36.0948 37.5103 37.2489 37.7288 39.1632 37.8928C40.6378 38.0295 42.0575 37.8201 43.1565 37.5923C44.8784 37.2278 44.7594 35.6333 44.1366 35.3418C39.09 32.9912 40.1981 33.9478 39.1907 33.1733C41.7552 30.1394 45.6204 26.9868 47.1316 16.7732C47.2506 15.9624 47.1499 15.4521 47.1316 14.7961C47.1224 14.3953 47.214 14.2405 47.672 14.1948C48.9359 14.0491 50.1632 13.7029 51.2898 13.0833C54.5596 11.2976 55.8784 8.36377 56.1898 4.84692C56.2357 4.30933 56.1807 3.75342 55.6128 3.47119ZM27.119 35.123C22.2281 31.2783 19.856 30.0117 18.8759 30.0664C17.96 30.1211 18.1249 31.1689 18.3263 31.8523C18.537 32.5264 18.8118 32.9912 19.1964 33.5833C19.462 33.9751 19.6453 34.5581 18.9309 34.9956C17.3555 35.9705 14.6169 34.6675 14.4886 34.6038C11.3014 32.7268 8.63611 30.2485 6.75842 26.8594C4.94495 23.5974 3.89172 20.0989 3.71765 16.3633C3.67188 15.4614 3.9375 15.1423 4.83508 14.9785C6.0166 14.7598 7.23474 14.7141 8.41626 14.8872C13.408 15.6162 17.6577 17.8484 21.2206 21.3835C23.2539 23.397 24.7926 25.8025 26.3772 28.1531C28.0624 30.6494 29.8759 33.0276 32.184 34.9773C32.9991 35.6606 33.6494 36.1799 34.2722 36.5627C32.3947 36.7722 29.2622 36.8179 27.119 35.123ZM29.4637 20.0442C29.4637 19.6433 29.7843 19.3245 30.1874 19.3245C30.2789 19.3245 30.3613 19.3425 30.4346 19.3699C30.5354 19.4065 30.627 19.4612 30.7002 19.543C30.8285 19.6707 30.9017 19.8528 30.9017 20.0442C30.9017 20.4451 30.5812 20.7639 30.1782 20.7639C29.7751 20.7639 29.4637 20.4451 29.4637 20.0442ZM36.7452 23.7798C36.2781 23.9712 35.811 24.135 35.3622 24.1533C34.6661 24.1897 33.9059 23.9072 33.4938 23.561C32.8527 23.0234 32.3947 22.7229 32.2023 21.7844C32.1199 21.3835 32.1656 20.7639 32.239 20.4087C32.4038 19.6433 32.2206 19.1514 31.6803 18.7048C31.2406 18.3403 30.6819 18.2402 30.0682 18.2402C29.8392 18.2402 29.6287 18.1399 29.4729 18.0579C29.2164 17.9304 29.0059 17.6116 29.2073 17.2197C29.2714 17.0923 29.5829 16.7825 29.6561 16.7278C30.4896 16.2539 31.4513 16.4089 32.3397 16.7642C33.1641 17.1013 33.7869 17.7209 34.6844 18.5955C35.6003 19.6523 35.7651 19.9441 36.2872 20.7366C36.6995 21.3562 37.075 21.9939 37.3314 22.7229C37.4871 23.1785 37.2856 23.552 36.7452 23.7798Z" fill="#4D6BFE"/>
	              </svg>
              <!-- AI头像 - SiliconFlow 硅基流动 (官方 logo from LobeHub lobe-icons) -->
              <svg v-else-if="currentModel.icon === 'siliconflow'" viewBox="0 0 100 100" fill="none" class="ai-avatar-icon">
	              <g transform="scale(4.1667) translate(0, 0)">
	                <path d="M22.956 6.521H12.522c-.577 0-1.044.468-1.044 1.044v3.13c0 .577-.466 1.044-1.043 1.044H1.044c-.577 0-1.044.467-1.044 1.044v4.174C0 17.533.467 18 1.044 18h10.434c.577 0 1.044-.467 1.044-1.043v-3.13c0-.578.466-1.044 1.043-1.044h9.391c.577 0 1.044-.467 1.044-1.044V7.565c0-.576-.467-1.044-1.044-1.044z" fill="#6E29F6"/>
	              </g>
	            </svg>
              <!-- AI头像 - OpenRouter -->
              <svg v-else-if="currentModel.icon === 'openrouter' || currentModel.icon === '🌐' || currentModel.id === 'openrouter'" viewBox="0 0 100 100" fill="none" class="ai-avatar-icon">
                <defs>
                  <linearGradient id="orGradient3" x1="0%" y1="0%" x2="100%" y2="100%">
                    <stop offset="0%" style="stop-color:#3B82F6;stop-opacity:1" />
                    <stop offset="100%" style="stop-color:#8B5CF6;stop-opacity:1" />
                  </linearGradient>
                </defs>
                <rect width="100" height="100" fill="url(#orGradient3)" rx="20"/>
                <circle cx="50" cy="50" r="30" stroke="white" stroke-width="3" fill="none"/>
                <ellipse cx="50" cy="50" rx="12" ry="30" stroke="white" stroke-width="2.5" fill="none"/>
                <line x1="20" y1="50" x2="80" y2="50" stroke="white" stroke-width="2.5"/>
                <line x1="50" y1="20" x2="50" y2="80" stroke="white" stroke-width="2.5"/>
                <path d="M 35 30 Q 50 35 65 30" stroke="white" stroke-width="2" fill="none"/>
                <path d="M 35 70 Q 50 65 65 70" stroke="white" stroke-width="2" fill="none"/>
              </svg>
              <!-- AI头像 - 自定义模型 -->
              <svg v-else-if="currentModel.icon === 'custom'" viewBox="0 0 100 100" fill="none" class="ai-avatar-icon">
                <defs>
                  <linearGradient id="customGradient3" x1="0%" y1="0%" x2="100%" y2="100%">
                    <stop offset="0%" style="stop-color:#10B981;stop-opacity:1" />
                    <stop offset="100%" style="stop-color:#059669;stop-opacity:1" />
                  </linearGradient>
                </defs>
                <rect width="100" height="100" fill="url(#customGradient3)" rx="20"/>
                <path d="M30 35 L50 25 L70 35 L70 65 L50 75 L30 65 Z" stroke="white" stroke-width="3" fill="none"/>
                <path d="M50 25 L50 75" stroke="white" stroke-width="2"/>
                <path d="M30 35 L70 65" stroke="white" stroke-width="2"/>
                <path d="M70 35 L30 65" stroke="white" stroke-width="2"/>
                <circle cx="50" cy="50" r="8" fill="white"/>
              </svg>
              <!-- AI头像 - 默认 -->
              <svg v-else viewBox="0 0 24 24" fill="none">
                <path d="M12 2C6.48 2 2 6.48 2 12s4.48 10 10 10 10-4.48 10-10S17.52 2 12 2zm0 18c-4.41 0-8-3.59-8-8s3.59-8 8-8 8 3.59 8 8-3.59 8-8 8z" fill="currentColor"/>
                <circle cx="12" cy="12" r="3" fill="currentColor"/>
              </svg>
            </div>
          </div>
          <div class="message-content">
            <div class="message-text">
              <div class="assistant-loading" role="status" aria-live="polite">
                <span class="assistant-loading-spinner">
                  <LoadingSpinner />
                </span>
                <span class="assistant-loading-text">{{ t('chat.thinking') }}</span>
              </div>
            </div>
          </div>
        </div>
    </div>

    <!-- 居中的输入区域（空对话时） -->
    <div class="centered-input-wrapper" v-if="messages.length === 0">
      <div class="greeting-header-centered">
        <h1 class="greeting-text">{{ greetingText }}</h1>
      </div>
      
      <InputArea 
        v-model="userInput"
        :selected-file="selectedFile"
        :is-processing="isProcessing"
        :centered="true"
        :current-model="currentModel"
        :available-models="props.availableModels"
        :deep-think="deepThinkEnabled"
        :kb-qa-enabled="kbQaEnabled"
        :kb-qa-top-k="kbRagTopK"
        :kb-qa-max-chunks="kbRagMaxChunks"
        :kb-qa-use-hybrid="kbUseHybrid"
        :kb-selected-count="selectedKbIds.length"
        :knowledge-bases="availableKnowledgeBases"
        :kb-selected-ids="selectedKbIds"
        @send="sendMessage"
        @stop="stopGeneration"
        @file-select="handleFileSelect"
        @remove-file="removeFile"
        @process-document="processDocument"
        @analyze-ai="analyzeWithAI"
        @model-change="switchModel"
        @deep-think-change="handleDeepThinkChange"
        @kb-qa-settings-change="handleKbQaSettingsChange"
        @kb-selection-change="handleKbSelectionChange"
      />
    </div>

    <!-- 底部输入区域（有对话时） -->
    <InputArea 
      v-else
      v-model="userInput"
      :selected-file="selectedFile"
      :is-processing="isProcessing"
      :current-model="currentModel"
      :available-models="props.availableModels"
      :deep-think="deepThinkEnabled"
      :kb-qa-enabled="kbQaEnabled"
      :kb-qa-top-k="kbRagTopK"
      :kb-qa-max-chunks="kbRagMaxChunks"
      :kb-qa-use-hybrid="kbUseHybrid"
      :kb-selected-count="selectedKbIds.length"
      :knowledge-bases="availableKnowledgeBases"
      :kb-selected-ids="selectedKbIds"
      @send="sendMessage"
      @stop="stopGeneration"
      @file-select="handleFileSelect"
      @remove-file="removeFile"
      @process-document="processDocument"
      @analyze-ai="analyzeWithAI"
      @model-change="switchModel"
      @deep-think-change="handleDeepThinkChange"
      @kb-qa-settings-change="handleKbQaSettingsChange"
      @kb-selection-change="handleKbSelectionChange"
    />
  </div>
</template>


<script setup>
import { ref, nextTick, watch, computed, onMounted, onBeforeUnmount } from 'vue'
import axios from 'axios'
import InputArea from './InputArea.vue'
import Toast from './Toast.vue'
import LoadingSpinner from './LoadingSpinner.vue'
import { useLanguage } from '../composables/useLanguage'
import { getKnowledgeBases } from '../api/index.js'

const { t } = useLanguage()

const props = defineProps({
  conversationId: [Number, String],
  initialMessages: {
    type: Array,
    default: () => []
  },
  showSidebar: {
    type: Boolean,
    default: true
  },
  knowledgeBases: {
    type: Array,
    default: () => []
  },
  availableModels: {
    type: Array,
    default: () => []
  }
})

const emit = defineEmits(['message-sent', 'messages-updated', 'toggle-sidebar', 'new-chat'])

const messages = ref([])
const selectedKbIds = ref([])
const availableKnowledgeBases = ref([])
const selectedFile = ref(null)
const isProcessing = ref(false)
const messagesArea = ref(null)
const userInput = ref('')
const inputTextarea = ref(null)
const showScrollButton = ref(false)
const isUserScrolling = ref(false) // 用户是否正在主动滚动
let scrollTimer = null // 滚动定时器
const showModelMenu = ref(false)
const abortController = ref(null) // 用于终止请求
const deepThinkEnabled = ref(false) // 深度思考开关
const kbQaEnabled = ref(true)
const kbRagTopK = ref(5)
const kbRagMaxChunks = ref(8)
const kbUseHybrid = ref(true)
const activeKbIds = computed(() => {
  if (!kbQaEnabled.value) return []
  return selectedKbIds.value
})
const currentModel = ref({
  id: 'zhipu',
  name: '智谱 GLM-4.7',
  icon: 'zhipu',
  description: '智谱AI大模型，适合中文对话'
})

const getAuthInfo = () => {
  try {
    const token = sessionStorage.getItem('access_token')
    const storedUser = sessionStorage.getItem('user')
    const userId = storedUser ? JSON.parse(storedUser)?.user_id : null
    return { token, userId }
  } catch (error) {
    console.warn('读取登录信息失败', error)
    return { token: null, userId: null }
  }
}

const userDisplayName = computed(() => {
  try {
    const storedUser = sessionStorage.getItem('user')
    if (!storedUser) return '用户'
    const parsed = JSON.parse(storedUser)
    return parsed?.username || parsed?.first_name || '用户'
  } catch (e) {
    return '用户'
  }
})

// availableModels 从父组件传入

const toggleModelMenu = () => {
  showModelMenu.value = !showModelMenu.value
}

// Toast提示状态
const toastVisible = ref(false)
const toastMessage = ref('')
const toastType = ref('success')

const showToast = (message, type = 'success') => {
  toastMessage.value = message
  toastType.value = type
  toastVisible.value = true
}

const KB_SELECTION_KEY = 'selectedKnowledgeBases'
const KB_SETTINGS_KEY = 'kbQaSettings'
const loadKbSettings = () => {
  const raw = localStorage.getItem(KB_SETTINGS_KEY)
  if (!raw) return
  try {
    const parsed = JSON.parse(raw)
    kbQaEnabled.value = parsed.enabled ?? true
    kbRagTopK.value = Number.isFinite(parsed.ragTopK) ? parsed.ragTopK : 5
    kbRagMaxChunks.value = Number.isFinite(parsed.ragMaxChunks) ? parsed.ragMaxChunks : 8
    kbUseHybrid.value = parsed.useHybrid ?? true
  } catch (e) {
    console.warn('读取知识库问答设置失败', e)
  }
}

const saveKbSettings = () => {
  localStorage.setItem(
    KB_SETTINGS_KEY,
    JSON.stringify({
      enabled: kbQaEnabled.value,
      ragTopK: kbRagTopK.value,
      ragMaxChunks: kbRagMaxChunks.value,
      useHybrid: kbUseHybrid.value
    })
  )
}

const handleKbQaSettingsChange = (settings) => {
  kbQaEnabled.value = settings.enabled
  kbRagTopK.value = settings.ragTopK
  kbRagMaxChunks.value = settings.ragMaxChunks
  kbUseHybrid.value = settings.useHybrid
  saveKbSettings()
}

// 切换深度思考
const handleDeepThinkChange = (enabled) => {
  deepThinkEnabled.value = enabled
  showToast(enabled ? '深度思考已开启' : '深度思考已关闭', 'info')
}

const switchModel = (model) => {
  if (!model) {
    console.warn('尝试切换到空模型，已忽略')
    return
  }
  currentModel.value = model
  showModelMenu.value = false
  localStorage.setItem('selectedModel', JSON.stringify(model))
  showToast(`已切换到 ${model.name}`, 'success')
}

// 监听可用模型变化，确保当前选中的模型仍然存在
watch(() => props.availableModels, (newModels) => {
  console.log('可用模型已更新:', newModels)
  if (newModels && newModels.length > 0) {
    // 检查当前选中的模型是否还在可用列表中
    const modelExists = newModels.find(m => m.id === currentModel.value?.id)
    if (!modelExists) {
      // 如果当前模型不存在，切换到第一个可用模型
      console.log('当前模型不存在，切换到:', newModels[0].name)
      currentModel.value = newModels[0]
      localStorage.setItem('selectedModel', JSON.stringify(newModels[0]))
    }
  } else {
    // 如果没有可用模型，清空当前模型
    console.log('没有可用模型，清空当前模型')
    currentModel.value = null
    localStorage.removeItem('selectedModel')
  }
}, { deep: true, immediate: true })

// 加载初始消息
onMounted(() => {
  messages.value = [...props.initialMessages]
  
  // 从 localStorage 恢复选择的模型
  const savedModel = localStorage.getItem('selectedModel')
  if (savedModel) {
    try {
      const model = JSON.parse(savedModel)
      // 确保恢复的模型在可用列表中
      const modelExists = props.availableModels.find(m => m.id === model.id)
      if (modelExists) {
        currentModel.value = model
      } else if (props.availableModels.length > 0) {
        currentModel.value = props.availableModels[0]
        localStorage.setItem('selectedModel', JSON.stringify(props.availableModels[0]))
      }
    } catch (e) {
      console.error('恢复模型选择失败:', e)
      if (props.availableModels.length > 0) {
        currentModel.value = props.availableModels[0]
      }
    }
  } else if (props.availableModels.length > 0) {
    currentModel.value = props.availableModels[0]
    localStorage.setItem('selectedModel', JSON.stringify(props.availableModels[0]))
  }
  
  loadKbSettings()

  // 确保聊天界面能拿到知识库列表（用于知识库问答）
  const syncKbsFromProps = () => {
    availableKnowledgeBases.value = Array.isArray(props.knowledgeBases) ? props.knowledgeBases : []
  }
  syncKbsFromProps()
  if (availableKnowledgeBases.value.length === 0) {
    getKnowledgeBases()
      .then((data) => {
        availableKnowledgeBases.value = Array.isArray(data) ? data : []
      })
      .catch((e) => {
        console.warn('加载知识库列表失败', e)
      })
  }

  // 从localStorage恢复已选择的知识库（兼容旧key：appliedKnowledgeBases）
  const loadSelectedKbs = () => {
    const raw = localStorage.getItem(KB_SELECTION_KEY) ?? localStorage.getItem('appliedKnowledgeBases')
    if (!raw) return
    try {
      const kbIds = JSON.parse(raw)
      const normalized = Array.isArray(kbIds) ? kbIds.map((id) => String(id)) : []
      selectedKbIds.value = [...new Set(normalized)]
    } catch (e) {
      console.error('解析知识库ID失败:', e)
    }
  }

  loadSelectedKbs()
  
  nextTick(() => {
    scrollToBottom()
  })
  
  // 点击外部关闭菜单
  document.addEventListener('click', handleClickOutside)
  
  // 代码块复制按钮事件委托
  document.addEventListener('click', handleCopyClick)
})

watch(
  () => props.knowledgeBases,
  (kbs) => {
    availableKnowledgeBases.value = Array.isArray(kbs) ? kbs : []
  },
  { deep: true }
)

watch(
  availableKnowledgeBases,
  (kbs) => {
    const valid = new Set((kbs || []).map((kb) => String(kb.id)))
    selectedKbIds.value = selectedKbIds.value.filter((id) => valid.has(String(id)))
  },
  { deep: true }
)

// 监听 conversationId 变化，更新消息列表
watch(
  () => props.conversationId,
  (newId, oldId) => {
    if (newId !== oldId) {
      // 切换对话时，重置消息列表
      messages.value = [...props.initialMessages]
      // 重置流式消息索引
      streamingMessageIndex.value = -1
      // 停止当前正在进行的请求
      if (isProcessing.value && abortController.value) {
        abortController.value.abort()
        abortController.value = null
        isProcessing.value = false
      }
      // 滚动到底部
      nextTick(() => {
        scrollToBottom()
      })
    }
  }
)

// 处理代码块复制按钮点击和思考块展开/折叠
const handleCopyClick = async (e) => {
  // 处理复制按钮
  if (e.target.classList.contains('copy-btn')) {
    const btn = e.target
    const codeBlock = btn.closest('.code-block')
    if (codeBlock) {
      const code = codeBlock.querySelector('code')
      if (code) {
        try {
          await navigator.clipboard.writeText(code.textContent)
          btn.textContent = t('chat.copied')
          btn.classList.add('copied')
          setTimeout(() => {
            btn.textContent = t('chat.copy')
            btn.classList.remove('copied')
          }, 2000)
        } catch (err) {
          console.error('复制失败:', err)
          btn.textContent = t('chat.copyFailed')
          setTimeout(() => {
            btn.textContent = t('chat.copy')
          }, 2000)
        }
      }
    }
  }
  
  // 移除了思考块的点击展开功能，因为现在使用简洁徽章样式
}

const handleClickOutside = (e) => {
  if (showModelMenu.value && !e.target.closest('.model-switcher')) {
    showModelMenu.value = false
  }
}

// 根据时间生成问候语
const greetingText = computed(() => {
  const hour = new Date().getHours()
  let greetingKey = ''
  if (hour < 6) greetingKey = 'chat.greeting.night'
  else if (hour < 9) greetingKey = 'chat.greeting.morning'
  else if (hour < 12) greetingKey = 'chat.greeting.morning'
  else if (hour < 14) greetingKey = 'chat.greeting.noon'
  else if (hour < 18) greetingKey = 'chat.greeting.afternoon'
  else if (hour < 22) greetingKey = 'chat.greeting.evening'
  else greetingKey = 'chat.greeting.night'
  
  return `${t(greetingKey)}，${userDisplayName.value}`
})

const handleFileSelect = (event) => {
  const file = event.target.files[0]
  if (file && file.name.endsWith('.docx')) {
    selectedFile.value = file
    addMessage('user', t('chat.fileSelected', { name: file.name }))
  }
}

const removeFile = () => {
  selectedFile.value = null
  addMessage('assistant', '已移除文档，请重新选择')
}

const getCurrentTime = () => {
  const now = new Date()
  return `${now.getHours().toString().padStart(2, '0')}:${now.getMinutes().toString().padStart(2, '0')}`
}

const addMessage = (type, text, modelIcon = null, options = {}) => {
  const { showThinking = true } = options
  // 对 assistant 消息进行思维链解析和 Markdown 解析（可按需隐藏思考过程）
  const processedText = type === 'assistant' ? formatMessageContent(text, showThinking) : text
  
  const message = { 
    type, 
    text: processedText,
    time: getCurrentTime()
  }
  
  // 如果是assistant消息，保存使用的模型图标
  if (type === 'assistant') {
    message.modelIcon = modelIcon || currentModel.value.icon
  }
  
  messages.value.push(message)
  // 通知父组件消息已更新
  emit('messages-updated', messages.value)
  // 添加新消息时总是滚动到底部
  nextTick(() => {
    scrollToBottom(false) // 使用 false 避免动画延迟
  })
}

const sendQuickQuestion = (question) => {
  userInput.value = question
  sendMessage()
}

const handleNewChat = () => {
  emit('new-chat')
}

const handleKbSelectionChange = (kbIds) => {
  const normalized = Array.isArray(kbIds) ? kbIds.map((id) => String(id)) : []
  selectedKbIds.value = [...new Set(normalized)]
  localStorage.setItem(KB_SELECTION_KEY, JSON.stringify(selectedKbIds.value))
}

// 组件卸载时移除监听
onBeforeUnmount(() => {
  document.removeEventListener('click', handleCopyClick)
  document.removeEventListener('click', handleClickOutside)
})

watch(
  selectedKbIds,
  (kbIds) => {
    localStorage.setItem(KB_SELECTION_KEY, JSON.stringify(kbIds))
  },
  { deep: true }
)

// Markdown 解析
const parseMarkdown = (text) => {
  if (!text) return text
  
  // 存储代码块，防止被其他规则影响
  const codeBlocks = []
  const inlineCodes = []
  
  // 1. 先提取代码块 ```language\ncode\n``` (支持多种格式)
  // 匹配: ```lang\ncode```, ```\ncode```, ```code```
  text = text.replace(/```([\w-]*)\s*\n?([\s\S]*?)```/g, (match, lang, code) => {
    const index = codeBlocks.length
    const escapedCode = code
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .trim()
    const langLabel = lang || 'code'
    const codeHtml = `<div class="code-block"><div class="code-header"><span class="code-lang">${langLabel}</span><button class="copy-btn">${t('chat.copy')}</button></div><pre><code>${escapedCode}</code></pre></div>`
    codeBlocks.push(codeHtml)
    return `%%CODEBLOCK${index}%%`
  })
  
  // 2. 提取行内代码 `code`
  text = text.replace(/`([^`\n]+)`/g, (match, code) => {
    const index = inlineCodes.length
    const escapedCode = code
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
    inlineCodes.push(`<code class="inline-code">${escapedCode}</code>`)
    return `%%INLINECODE${index}%%`
  })
  
  // 3. 处理标题 (### 标题)
  text = text.replace(/^### (.+)$/gm, '<h4>$1</h4>')
  text = text.replace(/^## (.+)$/gm, '<h3>$1</h3>')
  text = text.replace(/^# (.+)$/gm, '<h2>$1</h2>')
  
  // 4. 处理有序列表
  text = text.replace(/^(\d+)\.\s+(.+)$/gm, '<li class="ordered-item">$2</li>')
  
  // 5. 处理无序列表
  text = text.replace(/^[-*]\s+(.+)$/gm, '<li class="unordered-item">$1</li>')
  
  // 6. 加粗 **text** 或 __text__
  text = text.replace(/\*\*([^*]+)\*\*/g, '<strong>$1</strong>')
  text = text.replace(/__([^_]+)__/g, '<strong>$1</strong>')
  
  // 7. 斜体 *text*（避免使用 lookbehind，提升 Safari/旧 WebView 兼容性）
  // 规则：前面不能是 *，后面不能是 *（避免与加粗冲突）
  text = text.replace(/(^|[^*])\*([^*\n]+)\*(?!\*)/g, '$1<em>$2</em>')
  
  // 8. 换行
  text = text.replace(/\n/g, '<br>')
  
  // 9. 恢复行内代码
  for (let i = 0; i < inlineCodes.length; i++) {
    text = text.replace(`%%INLINECODE${i}%%`, inlineCodes[i])
  }
  
  // 10. 恢复代码块 (代码块中的<br>需要还原为换行)
  for (let i = 0; i < codeBlocks.length; i++) {
    text = text.replace(`%%CODEBLOCK${i}%%`, codeBlocks[i])
  }
  
  // 11. 包装连续的列表项
  text = text.replace(/(<li class="ordered-item">.*?<\/li>(<br>)*)+/g, (match) => {
    return '<ol class="md-list">' + match.replace(/<br>/g, '') + '</ol>'
  })
  text = text.replace(/(<li class="unordered-item">.*?<\/li>(<br>)*)+/g, (match) => {
    return '<ul class="md-list">' + match.replace(/<br>/g, '') + '</ul>'
  })
  
  return text
}

// 解析思维链内容
const parseThinkingContent = (text) => {
  // 支持多种格式的思维链标签
  // 1. 标准格式: <think>...</think>
  // 2. 不完整格式: think>...</think> 或 <think>...
  let thinking = ''
  let answer = text
  
  // 尝试匹配标准格式
  const standardRegex = /<think>([\s\S]*?)<\/think>/gi
  let match
  while ((match = standardRegex.exec(text)) !== null) {
    thinking += match[1].trim() + '\n'
  }
  
  if (thinking) {
    // 移除标准格式的思考标签
    answer = text.replace(standardRegex, '').trim()
  } else {
    // 尝试匹配不完整格式 (think>...这是我的最终答案)
    const incompleteRegex = /(?:^|\s)think>([\s\S]*?)(?:这是我的最终答案|$)/gi
    while ((match = incompleteRegex.exec(text)) !== null) {
      thinking += match[1].trim() + '\n'
    }
    
    if (thinking) {
      // 移除不完整格式的内容，保留最终答案部分
      const answerMatch = text.match(/这是我的最终答案[：:]\s*([\s\S]*)/i)
      if (answerMatch) {
        answer = answerMatch[1].trim()
      } else {
        answer = text.replace(incompleteRegex, '').trim()
      }
    }
  }
  
  return { thinking: thinking.trim(), answer }
}

// 格式化消息内容（处理思维链和Markdown）
const formatMessageContent = (text, showThinking = true) => {
  const { thinking, answer } = parseThinkingContent(text)
  
  // 解析 Markdown
  const parsedThinking = parseMarkdown(thinking)
  const parsedAnswer = parseMarkdown(answer)
  
  if (thinking && showThinking) {
    // 计算思考时间（简单估算）
    const thinkingTime = Math.ceil(thinking.length / 50)
    return `<div class="thinking-section">
      <div class="thinking-badge">
        <svg viewBox="0 0 24 24" fill="none" class="thinking-icon">
          <path d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" stroke="currentColor" stroke-width="2"/>
        </svg>
        <span>${t('chat.thoughtComplete', { seconds: thinkingTime })}</span>
      </div>
      <div class="thinking-process">${parsedThinking}</div>
    </div>
    <div class="answer-block">${parsedAnswer}</div>`
  }
  
  return parsedAnswer
}

// 终止对话
const stopGeneration = () => {
  if (abortController.value) {
    abortController.value.abort()
    abortController.value = null
    isProcessing.value = false
    showToast(t('chat.stopped'), 'info')
  }
}

// 流式消息的引用
const streamingMessageIndex = ref(-1)

const sendMessage = async () => {
  const message = userInput.value.trim()
  if (!message && !selectedFile.value) return
  
  if (message) {
    addMessage('user', message)
    emit('message-sent', message)
    userInput.value = ''
  }
  
  isProcessing.value = true
  
  // 创建新的 AbortController
  abortController.value = new AbortController()
  
  // 流式输出条件优化：深度思考模式或普通对话都使用流式
  // 只有使用知识库时才使用普通模式（因为RAG需要完整上下文）
  const useStream = activeKbIds.value.length === 0
  
  // 判断是否是自定义模型
  const isCustomModel = String(currentModel.value.id).startsWith('custom_')
  const apiConfigId = isCustomModel ? currentModel.value.apiConfigId : null
  
  console.log('发送消息:', {
    message,
    model: currentModel.value?.id,
    knowledge_base_ids: activeKbIds.value,
    deepThink: deepThinkEnabled.value,
    useStream,
    isCustomModel,
    apiConfigId,
    kbQaEnabled: kbQaEnabled.value,
    kbRagTopK: kbRagTopK.value,
    kbRagMaxChunks: kbRagMaxChunks.value,
    kbUseHybrid: kbUseHybrid.value
  })
  
  try {
    if (useStream) {
      // 深度思考模式 - 流式输出
      await sendStreamMessage(message)
    } else {
      // 普通模式
      const { userId } = getAuthInfo()
      const requestData = {
        message: message,
        hasFile: !!selectedFile.value,
        model: isCustomModel ? 'custom' : currentModel.value.id,
        knowledge_base_ids: activeKbIds.value,
        kb_qa_enabled: kbQaEnabled.value,
        rag_top_k: kbRagTopK.value,
        rag_max_chunks: kbRagMaxChunks.value,
        use_hybrid: kbUseHybrid.value
      }

      if (userId) {
        requestData.user_id = userId
      }
      
      // 如果是自定义模型，传递 apiConfigId
      if (apiConfigId) {
        requestData.api_config_id = apiConfigId
      }
      
      const response = await axios.post('/api/chat/', requestData, {
        signal: abortController.value.signal
      })
      
      addMessage('assistant', response.data.reply, null, { showThinking: deepThinkEnabled.value })
    }
  } catch (error) {
    if (error.name === 'CanceledError' || error.code === 'ERR_CANCELED' || error.name === 'AbortError') {
      addMessage('assistant', `⏹️ ${t('chat.stopped')}`)
    } else {
      console.error('聊天错误:', error)
      addMessage('assistant', `❌ ${t('chat.failed', { message: error.response?.data?.error || error.message || t('common.networkError') })}`)
    }
  } finally {
    isProcessing.value = false
    abortController.value = null
    streamingMessageIndex.value = -1
  }
}

// 流式发送消息
const sendStreamMessage = async (message) => {
  // 先添加一个空的助手消息
  const msgIndex = messages.value.length
  messages.value.push({
    type: 'assistant',
    text: '',
    time: getCurrentTime(),
    modelIcon: currentModel.value.icon,
    isStreaming: true
  })
  streamingMessageIndex.value = msgIndex
  emit('messages-updated', messages.value)
  
  let fullContent = ''
  let inThinking = false
  let thinkingContent = ''
  let answerContent = ''
  
  try {
    const { token, userId } = getAuthInfo()
    const headers = {
      'Content-Type': 'application/json',
    }
    if (token) {
      headers['Authorization'] = `Bearer ${token}`
    }

    const payload = {
      message: message,
      model: currentModel.value.id,
      hasFile: !!selectedFile.value,
      knowledge_base_ids: activeKbIds.value
    }

    if (userId) {
      payload.user_id = userId
    }

    const response = await fetch('/api/chat/stream/', {
      method: 'POST',
      headers,
      body: JSON.stringify(payload),
      signal: abortController.value.signal
    })
    
    const reader = response.body.getReader()
    const decoder = new TextDecoder()
    
    while (true) {
      const { done, value } = await reader.read()
      if (done) break
      
      const chunk = decoder.decode(value)
      const lines = chunk.split('\n')
      
      for (const line of lines) {
        if (line.startsWith('data: ')) {
          try {
            const data = JSON.parse(line.slice(6))
            
            if (data.error) {
              messages.value[msgIndex].text = `❌ ${t('common.error', { message: data.error })}`
              messages.value[msgIndex].isStreaming = false
              return
            }
            
              if (data.done) {
                messages.value[msgIndex].isStreaming = false
                // 最终格式化
                messages.value[msgIndex].text = formatMessageContent(fullContent, true)
                emit('messages-updated', messages.value)
                return
            }
            
            if (data.content) {
              fullContent += data.content
              
              // 实时解析思维链状态
              if (fullContent.includes('<think>') && !fullContent.includes('</think>')) {
                // 正在思考中
                inThinking = true
                const thinkStart = fullContent.indexOf('<think>') + 7
                thinkingContent = fullContent.slice(thinkStart)
                
                // 显示思考中的状态
                messages.value[msgIndex].text = `<div class="thinking-section">
                  <div class="thinking-badge streaming">
                    <svg viewBox="0 0 24 24" fill="none" class="thinking-icon">
                      <path d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" stroke="currentColor" stroke-width="2"/>
                    </svg>
                    <span>${t('chat.thinking')}</span>
                    <div class="thinking-spinner"></div>
                  </div>
                  <div class="thinking-process">${parseMarkdown(thinkingContent)}</div>
                </div>`
              } else if (fullContent.includes('</think>')) {
                // 思考完成，开始输出答案
                inThinking = false
                const { thinking, answer } = parseThinkingContent(fullContent)
                const thinkingTime = Math.ceil(thinking.length / 50)
                
                messages.value[msgIndex].text = `<div class="thinking-section">
                  <div class="thinking-badge">
                    <svg viewBox="0 0 24 24" fill="none" class="thinking-icon">
                      <path d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" stroke="currentColor" stroke-width="2"/>
                    </svg>
                    <span>${t('chat.thoughtComplete', { seconds: thinkingTime })}</span>
                  </div>
                  <div class="thinking-process">${parseMarkdown(thinking)}</div>
                </div>
                <div class="answer-block">${parseMarkdown(answer)}</div>`
              } else {
                // 没有思维链标签，应用 Markdown 解析后显示
                messages.value[msgIndex].text = parseMarkdown(fullContent)
              }
              
              // 滚动到底部（智能滚动：如果用户不在查看历史消息）
              smartScrollToBottom()
            }
          } catch (e) {
            // 忽略解析错误
          }
        }
      }
    }
  } catch (error) {
    if (error.name === 'AbortError') {
      messages.value[msgIndex].text = `⏹️ ${t('chat.stopped')}`
    } else {
      messages.value[msgIndex].text = `❌ ${t('chat.streamFailed', { message: error.message })}`
    }
    messages.value[msgIndex].isStreaming = false
  }
}

// 滚动到底部
const scrollToBottom = (smooth = true) => {
  if (!messagesArea.value) return

  // 使用双重 requestAnimationFrame 确保 DOM 完全渲染
  nextTick(() => {
    requestAnimationFrame(() => {
      if (messagesArea.value) {
        const scrollHeight = messagesArea.value.scrollHeight
        messagesArea.value.scrollTo({
          top: scrollHeight,
          behavior: smooth ? 'smooth' : 'auto'
        })
      }
    })
  })
}

// 智能滚动到底部（考虑用户是否正在查看历史消息）
const smartScrollToBottom = () => {
  if (!messagesArea.value) return

  const { scrollTop, scrollHeight, clientHeight } = messagesArea.value
  const distanceToBottom = scrollHeight - scrollTop - clientHeight

  // 如果距离底部超过 150px，说明用户在查看历史消息，不自动滚动
  if (distanceToBottom > 150) {
    showScrollButton.value = true
    return
  }

  // 使用双重 requestAnimationFrame 确保 DOM 渲染完成后再滚动
  requestAnimationFrame(() => {
    requestAnimationFrame(() => {
      if (messagesArea.value) {
        const newScrollHeight = messagesArea.value.scrollHeight
        messagesArea.value.scrollTo({
          top: newScrollHeight,
          behavior: 'auto' // 流式更新时使用 auto，避免动画延迟
        })
      }
    })
  })
}

// 处理滚动事件
const handleScroll = () => {
  if (!messagesArea.value) return
  const { scrollTop, scrollHeight, clientHeight } = messagesArea.value
  const distanceToBottom = scrollHeight - scrollTop - clientHeight

  // 如果距离底部超过 100px，显示滚动按钮
  showScrollButton.value = distanceToBottom > 100

  // 标记用户正在滚动
  isUserScrolling.value = true

  // 清除之前的定时器
  if (scrollTimer) {
    clearTimeout(scrollTimer)
  }

  // 500ms 后如果没有滚动事件，认为用户停止滚动
  scrollTimer = setTimeout(() => {
    isUserScrolling.value = false
  }, 500)
}

// 自动调整输入框高度
watch(userInput, () => {
  nextTick(() => {
    if (inputTextarea.value) {
      inputTextarea.value.style.height = 'auto'
      inputTextarea.value.style.height = Math.min(inputTextarea.value.scrollHeight, 120) + 'px'
    }
  })
})

const processDocument = async () => {
  if (!selectedFile.value) return
  
  isProcessing.value = true
  addMessage('user', t('doc.process.start'))
  
  try {
    const formData = new FormData()
    formData.append('file', selectedFile.value)
    
    const response = await axios.post('/api/process', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    
    addMessage('assistant', `✅ ${t('doc.process.done')}<br>${t('doc.process.replacedCount', { count: response.data.replaced_count })}<br>${t('doc.process.variables', { list: response.data.variables.join(', ') })}`)
  } catch (error) {
    addMessage('assistant', `❌ ${t('doc.process.failed', { message: error.message })}`)
  } finally {
    isProcessing.value = false
  }
}


const analyzeWithAI = async () => {
  if (!selectedFile.value) return
  
  isProcessing.value = true
  addMessage('user', t('doc.analyze.start'))
  
  try {
    const formData = new FormData()
    formData.append('file', selectedFile.value)
    
    const response = await axios.post('/api/analyze', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    
    addMessage('assistant', `🤖 AI分析结果:<br><pre>${response.data.analysis}</pre>`)
  } catch (error) {
    addMessage('assistant', `❌ AI分析失败: ${error.message}`)
  } finally {
    isProcessing.value = false
  }
}
</script>


<style scoped>
.chat-container {
  width: 100%;
  height: 100vh;
  display: flex;
  flex-direction: column;
  background: var(--bg-primary);
  overflow: hidden;
  position: relative;
  transition: background-color 0.3s ease;
}

.floating-buttons {
  position: fixed;
  top: 16px;
  left: 16px;
  display: flex;
  flex-direction: column;
  gap: 8px;
  z-index: 1000;
}

.floating-btn {
  width: 40px;
  height: 40px;
  border: none;
  background: var(--bg-secondary);
  border-radius: 8px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--text-secondary);
  transition: all 0.2s;
  padding: 0;
}

.floating-btn:hover {
  background: var(--hover-bg);
  color: var(--text-primary);
}

.floating-btn svg {
  width: 20px;
  height: 20px;
  flex-shrink: 0;
}

.new-chat-btn:hover {
  background: var(--accent-color);
  color: white;
}

.chat-container.empty-chat {
  justify-content: flex-start;
  align-items: center;
  padding-top: 20vh;
}

/* 模型切换栏 */
.model-switcher {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 12px 60px;
  background: var(--bg-tertiary);
  border-bottom: 1px solid var(--border-color);
  position: relative;
  z-index: 100;
}

.model-info {
  display: flex;
  align-items: center;
  gap: 8px;
}

.model-icon {
  width: 20px;
  height: 20px;
  color: var(--accent-color);
}

.current-model-name {
  font-size: 14px;
  font-weight: 500;
  color: var(--text-primary);
}

.switch-model-btn {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  background: var(--bg-primary);
  border: 1px solid var(--border-color);
  border-radius: 6px;
  font-size: 13px;
  color: var(--text-secondary);
  cursor: pointer;
  transition: all 0.2s;
}

.switch-model-btn:hover {
  border-color: var(--accent-color);
  color: var(--accent-color);
}

.switch-model-btn svg {
  width: 16px;
  height: 16px;
}

.model-menu {
  position: absolute;
  top: 100%;
  right: 60px;
  margin-top: 8px;
  background: var(--bg-primary);
  border-radius: 12px;
  box-shadow: 0 8px 24px var(--shadow);
  min-width: 320px;
  overflow: hidden;
  z-index: 1000;
}

.model-menu-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  border-bottom: 1px solid var(--border-color);
}

.model-menu-header h3 {
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
}

.close-menu-btn {
  background: none;
  border: none;
  color: #999;
  cursor: pointer;
  padding: 4px;
  transition: color 0.2s;
}

.close-menu-btn:hover {
  color: var(--text-primary);
}

.close-menu-btn svg {
  width: 20px;
  height: 20px;
}

.model-list {
  padding: 8px;
}

.model-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
}

.model-item:hover {
  background: var(--hover-bg);
}

.model-item.active {
  background: var(--accent-bg);
}

.model-item-icon {
  font-size: 32px;
  flex-shrink: 0;
}

.model-item-info {
  flex: 1;
  min-width: 0;
}

.model-item-name {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
  margin-bottom: 4px;
}

.model-item-desc {
  font-size: 12px;
  color: var(--text-tertiary);
  line-height: 1.4;
}

.check-icon {
  width: 20px;
  height: 20px;
  color: var(--accent-color);
  flex-shrink: 0;
}

.dropdown-enter-active,
.dropdown-leave-active {
  transition: all 0.2s ease;
}

.dropdown-enter-from,
.dropdown-leave-to {
  opacity: 0;
  transform: translateY(-10px);
}

.centered-input-wrapper {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  width: 100%;
  max-width: 900px;
  padding: 0 30px;
  position: relative;
}

.greeting-header-centered {
  text-align: center;
  margin-bottom: 40px;
}

.greeting-header-centered .greeting-text {
  font-size: 36px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
}

/* 模型菜单样式已移至InputArea组件 */

.greeting-header {
  padding: 40px 60px 20px;
  text-align: center;
}

.greeting-text {
  font-size: 32px;
  font-weight: 600;
  color: var(--text-primary);
  margin: 0;
}

.messages-area {
  flex: 1;
  overflow-y: auto;
  overflow-x: hidden;
  padding: 20px 60px;
  display: flex;
  flex-direction: column;
  gap: 20px;
  position: relative;
  scroll-behavior: smooth;
  min-height: 0;
}

.scroll-to-bottom {
  position: absolute;
  bottom: 20px;
  right: 20px;
  width: 44px;
  height: 44px;
  border-radius: 50%;
  background: var(--accent-gradient);
  border: none;
  color: white;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 4px 12px var(--focus-ring);
  transition: all 0.3s;
  z-index: 10;
}

.scroll-to-bottom:hover {
  transform: translateY(-2px);
  box-shadow: 0 6px 16px var(--focus-ring);
}

.scroll-to-bottom svg {
  width: 20px;
  height: 20px;
}

.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.3s, transform 0.3s;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
  transform: scale(0.8);
}



.message {
  display: flex;
  gap: 12px;
  animation: slideIn 0.3s ease;
  align-items: flex-start;
}

@keyframes slideIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.message.user {
  flex-direction: row-reverse;
}

.message.assistant {
  flex-direction: row;
}

.message-avatar {
  flex-shrink: 0;
}

.avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: white;
}

.avatar.user {
  background: var(--bg-primary);
  overflow: hidden;
}

.avatar.user svg {
  width: 36px;
  height: 36px;
}

.avatar.assistant {
  background: var(--bg-primary);
  border: 1px solid var(--border-color);
}

.avatar svg {
  width: 20px;
  height: 20px;
}

.ai-avatar-icon {
  width: 28px;
  height: 28px;
}

.message-content {
  max-width: 70%;
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.message-text {
  padding: 12px 16px;
  border-radius: 16px;
  word-wrap: break-word;
  line-height: 1.6;
}


.message.user .message-text {
  background: var(--user-message-bg);
  color: var(--text-primary);
  border-bottom-right-radius: 4px;
}

.message.assistant .message-text {
  background: var(--bg-secondary);
  color: var(--text-primary);
  border-bottom-left-radius: 4px;
}

.message-time {
  font-size: 11px;
  color: #999;
  padding: 0 4px;
}

.message.user .message-time {
  text-align: right;
}

.assistant-loading {
  display: flex;
  align-items: center;
  gap: 10px;
  min-height: 18px;
}

.assistant-loading-spinner {
  position: relative;
  width: 14px;
  height: 14px;
  flex: 0 0 14px;
}

.assistant-loading-text {
  font-size: 13px;
  color: var(--text-tertiary);
}

.typing-indicator {
  display: flex;
  gap: 4px;
  padding: 8px 0;
}

.typing-indicator span {
  width: 8px;
  height: 8px;
  background: #999;
  border-radius: 50%;
  animation: typing 1.4s infinite;
}

.typing-indicator span:nth-child(2) {
  animation-delay: 0.2s;
}

.typing-indicator span:nth-child(3) {
  animation-delay: 0.4s;
}

@keyframes typing {
  0%, 60%, 100% {
    transform: translateY(0);
  }
  30% {
    transform: translateY(-10px);
  }
}

/* 模型菜单样式保留 */

/* 思维链样式 - 简洁徽章样式 */
.message-text :deep(.thinking-section) {
  margin-bottom: 16px;
}

.message-text :deep(.thinking-badge) {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 4px 0;
  margin-bottom: 8px;
  font-size: 13px;
  color: var(--text-tertiary);
}

.message-text :deep(.thinking-badge .thinking-icon) {
  width: 16px;
  height: 16px;
  color: var(--accent-color);
  flex-shrink: 0;
}

.message-text :deep(.thinking-badge.streaming .thinking-icon) {
  animation: pulse-glow 1.5s ease-in-out infinite;
}

@keyframes pulse-glow {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

.message-text :deep(.thinking-badge span) {
  font-size: 13px;
  color: var(--text-tertiary);
}

.message-text :deep(.thinking-spinner) {
  width: 14px;
  height: 14px;
  border: 2px solid var(--focus-ring);
  border-top-color: var(--accent-color);
  border-radius: 50%;
  animation: spin 0.8s linear infinite;
  margin-left: 2px;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

/* 思考过程内容 */
.message-text :deep(.thinking-process) {
  padding: 12px 16px;
  background: var(--bg-secondary);
  border-left: 3px solid var(--accent-color);
  border-radius: 4px;
  font-size: 13px;
  color: var(--text-secondary);
  line-height: 1.6;
  margin-bottom: 12px;
}

.message-text :deep(.thinking-process p) {
  margin: 0 0 8px 0;
}

.message-text :deep(.thinking-process p:last-child) {
  margin-bottom: 0;
}

/* 答案区块样式 */
.message-text :deep(.answer-block) {
  line-height: 1.7;
  padding-top: 4px;
}

.message-text :deep(.answer-block)::before {
  content: '';
  display: block;
  height: 0;
}

/* Markdown 样式 */
.message-text :deep(strong) {
  font-weight: 600;
  color: var(--text-primary);
}

.message-text :deep(em) {
  font-style: italic;
}

/* 行内代码样式 */
.message-text :deep(.inline-code),
.message-text :deep(code:not(.code-block code)) {
  background: var(--accent-bg);
  padding: 2px 6px;
  border-radius: 4px;
  font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
  font-size: 0.9em;
  color: var(--accent-color);
}

/* 代码块样式 */
.message-text :deep(.code-block) {
  background: #1e1e1e;
  border-radius: 8px;
  margin: 12px 0;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
}

.message-text :deep(.code-header) {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 12px;
  background: #2d2d2d;
  border-bottom: 1px solid #3d3d3d;
}

.message-text :deep(.code-lang) {
  font-size: 12px;
  color: #888;
  font-family: 'Consolas', 'Monaco', monospace;
  text-transform: lowercase;
}

.message-text :deep(.copy-btn) {
  background: transparent;
  border: 1px solid #555;
  color: #aaa;
  padding: 4px 10px;
  border-radius: 4px;
  font-size: 12px;
  cursor: pointer;
  transition: all 0.2s;
}

.message-text :deep(.copy-btn:hover) {
  background: #3d3d3d;
  color: #fff;
  border-color: #666;
}

.message-text :deep(.copy-btn.copied) {
  background: #4caf50;
  border-color: #4caf50;
  color: #fff;
}

.message-text :deep(.code-block pre) {
  margin: 0;
  padding: 14px;
  overflow-x: auto;
}

.message-text :deep(.code-block code) {
  font-family: 'Consolas', 'Monaco', 'Courier New', monospace;
  font-size: 13px;
  line-height: 1.5;
  color: #d4d4d4;
  background: transparent;
  padding: 0;
  white-space: pre;
  display: block;
}

/* 代码块滚动条 */
.message-text :deep(.code-block pre::-webkit-scrollbar) {
  height: 6px;
}

.message-text :deep(.code-block pre::-webkit-scrollbar-thumb) {
  background: #555;
  border-radius: 3px;
}

.message-text :deep(.code-block pre::-webkit-scrollbar-track) {
  background: #2d2d2d;
}

/* Markdown 列表样式 */
.message-text :deep(.md-list) {
  margin: 8px 0;
  padding-left: 24px;
}

.message-text :deep(.md-list li) {
  margin: 4px 0;
  line-height: 1.6;
}

.message-text :deep(.ordered-item) {
  list-style-type: decimal;
}

.message-text :deep(.unordered-item) {
  list-style-type: disc;
}

/* Markdown 标题样式 */
.message-text :deep(h2) {
  font-size: 1.3em;
  font-weight: 600;
  margin: 16px 0 8px 0;
  color: var(--text-primary);
}

.message-text :deep(h3) {
  font-size: 1.15em;
  font-weight: 600;
  margin: 12px 0 6px 0;
  color: var(--text-primary);
}

.message-text :deep(h4) {
  font-size: 1.05em;
  font-weight: 600;
  margin: 10px 0 4px 0;
  color: var(--text-primary);
}



.message-text :deep(.thinking-spinner) {
  width: 16px;
  height: 16px;
  border: 2px solid var(--focus-ring);
  border-top-color: var(--accent-color);
  border-radius: 50%;
  animation: spin 1s linear infinite;
  margin-left: auto;
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

</style>
