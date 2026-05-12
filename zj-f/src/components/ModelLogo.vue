<template>
  <!-- 智谱图标 -->
  <svg v-if="resolvedIcon === 'zhipu'" viewBox="0 0 100 100" fill="none" class="model-logo-svg">
    <circle cx="50" cy="15" r="3" fill="#1E90FF" />
    <circle cx="30" cy="25" r="8" fill="#1E90FF" />
    <circle cx="70" cy="25" r="8" fill="#1E90FF" />
    <circle cx="18" cy="45" r="5" fill="#1E90FF" />
    <circle cx="82" cy="45" r="5" fill="#1E90FF" />
    <circle cx="50" cy="35" r="10" fill="#1E90FF" />
    <circle cx="28" cy="60" r="10" fill="#1E90FF" />
    <circle cx="72" cy="60" r="10" fill="#1E90FF" />
    <circle cx="50" cy="75" r="12" fill="#1E90FF" />
    <circle cx="35" cy="85" r="8" fill="#1E90FF" />
    <circle cx="65" cy="85" r="8" fill="#1E90FF" />
    <circle cx="12" cy="70" r="6" fill="#1E90FF" />
    <circle cx="88" cy="70" r="6" fill="#1E90FF" />
    <circle cx="50" cy="95" r="3" fill="#1E90FF" />
    <circle cx="8" cy="35" r="3" fill="#1E90FF" />
    <circle cx="92" cy="35" r="3" fill="#1E90FF" />
    <path d="M50 35 Q40 50 28 60 Q35 70 50 75 Q65 70 72 60 Q60 50 50 35" fill="#1E90FF" opacity="0.8" />
  </svg>

  <!-- 讯飞星火图标 -->
  <svg v-else-if="resolvedIcon === 'xfyun'" viewBox="0 0 100 100" fill="none" class="model-logo-svg">
    <path
      d="M30 85 Q25 70 25 55 Q25 35 35 25 Q40 20 45 25 Q42 35 42 45 Q42 55 38 65 Q35 72 30 85 Z"
      fill="#40E0D0"
    />
    <path
      d="M50 90 Q45 75 45 60 Q45 40 55 28 Q60 22 65 28 Q62 40 62 52 Q62 65 58 78 Q55 85 50 90 Z"
      fill="#4169E1"
    />
    <path
      d="M70 75 Q68 65 68 55 Q68 40 75 30 Q78 25 82 30 Q80 40 80 50 Q80 58 77 65 Q75 70 70 75 Z"
      fill="#FF3333"
    />
    <path
      d="M48 70 Q46 62 46 54 Q46 45 50 40 Q52 38 54 40 Q52 46 52 54 Q52 62 50 68 Q49 70 48 70 Z"
      fill="white"
      opacity="0.6"
    />
  </svg>

  <!-- Moonshot 图标 -->
  <svg v-else-if="resolvedIcon === 'moonshot'" viewBox="0 0 100 100" fill="none" class="model-logo-svg">
    <rect width="100" height="100" fill="#000000" />
    <rect x="23" y="25" width="11" height="53" fill="#FFFFFF" />
    <path d="M34 45 L55 25 L66 25 L66 35 L45 55 Z" fill="#FFFFFF" />
    <path d="M45 55 L66 78 L66 88 L55 88 L34 65 Z" fill="#FFFFFF" />
    <circle cx="72" cy="30" r="7" fill="#4A7FFF" />
  </svg>

  <!-- DeepSeek 图标 -->
  <svg
    v-else-if="resolvedIcon === 'deepseek'"
    viewBox="0 0 56.1898 41.3594"
    fill="none"
    class="model-logo-svg"
  >
    <path
      d="M55.6128 3.47119C55.0175 3.17944 54.7611 3.73535 54.413 4.01782C54.2939 4.10889 54.1932 4.22729 54.0924 4.33667C53.2223 5.26587 52.2057 5.87646 50.8776 5.80347C48.9359 5.69409 47.2781 6.30469 45.8126 7.78979C45.5012 5.9585 44.4663 4.86499 42.8909 4.16357C42.0667 3.79907 41.2332 3.43457 40.6561 2.64185C40.2532 2.07715 40.1432 1.44849 39.9418 0.828857C39.8135 0.455322 39.6853 0.0725098 39.2548 0.00878906C38.7877 -0.0639648 38.6045 0.327637 38.4213 0.655762C37.6886 1.99512 37.4047 3.47119 37.4321 4.96533C37.4962 8.32739 38.9159 11.0059 41.7369 12.9102C42.0575 13.1289 42.1399 13.3474 42.0392 13.6665C41.8468 14.3225 41.6178 14.9602 41.4164 15.6162C41.2881 16.0354 41.0957 16.1265 40.647 15.9441C39.0991 15.2974 37.7618 14.3406 36.5803 13.1836C34.5745 11.2429 32.761 9.10181 30.4988 7.42529C29.9675 7.03345 29.4363 6.66919 28.8867 6.32275C26.5786 4.08154 29.189 2.24097 29.7935 2.02246C30.4254 1.79468 30.0133 1.01099 27.9708 1.02026C25.9283 1.0293 24.0599 1.71265 21.6786 2.62378C21.3306 2.7605 20.9641 2.8606 20.5886 2.94263C18.4271 2.53271 16.1831 2.44141 13.8384 2.70581C9.42371 3.19775 5.89758 5.28418 3.30554 8.84668C0.191406 13.1289 -0.54126 17.9941 0.356323 23.0691C1.29968 28.4172 4.02905 32.8452 8.22388 36.3076C12.5745 39.8972 17.5845 41.6558 23.2997 41.3186C26.771 41.1182 30.6361 40.6536 34.9958 36.9636C36.0948 37.5103 37.2489 37.7288 39.1632 37.8928C40.6378 38.0295 42.0575 37.8201 43.1565 37.5923C44.8784 37.2278 44.7594 35.6333 44.1366 35.3418C39.09 32.9912 40.1981 33.9478 39.1907 33.1733C41.7552 30.1394 45.6204 26.9868 47.1316 16.7732C47.2506 15.9624 47.1499 15.4521 47.1316 14.7961C47.1224 14.3953 47.214 14.2405 47.672 14.1948C48.9359 14.0491 50.1632 13.7029 51.2898 13.0833C54.5596 11.2976 55.8784 8.36377 56.1898 4.84692C56.2357 4.30933 56.1807 3.75342 55.6128 3.47119ZM27.119 35.123C22.2281 31.2783 19.856 30.0117 18.8759 30.0664C17.96 30.1211 18.1249 31.1689 18.3263 31.8523C18.537 32.5264 18.8118 32.9912 19.1964 33.5833C19.462 33.9751 19.6453 34.5581 18.9309 34.9956C17.3555 35.9705 14.6169 34.6675 14.4886 34.6038C11.3014 32.7268 8.63611 30.2485 6.75842 26.8594C4.94495 23.5974 3.89172 20.0989 3.71765 16.3633C3.67188 15.4614 3.9375 15.1423 4.83508 14.9785C6.0166 14.7598 7.23474 14.7141 8.41626 14.8872C13.408 15.6162 17.6577 17.8484 21.2206 21.3835C23.2539 23.397 24.7926 25.8025 26.3772 28.1531C28.0624 30.6494 29.8759 33.0276 32.184 34.9773C32.9991 35.6606 33.6494 36.1799 34.2722 36.5627C32.3947 36.7722 29.2622 36.8179 27.119 35.123ZM29.4637 20.0442C29.4637 19.6433 29.7843 19.3245 30.1874 19.3245C30.2789 19.3245 30.3613 19.3425 30.4346 19.3699C30.5354 19.4065 30.627 19.4612 30.7002 19.543C30.8285 19.6707 30.9017 19.8528 30.9017 20.0442C30.9017 20.4451 30.5812 20.7639 30.1782 20.7639C29.7751 20.7639 29.4637 20.4451 29.4637 20.0442ZM36.7452 23.7798C36.2781 23.9712 35.811 24.135 35.3622 24.1533C34.6661 24.1897 33.9059 23.9072 33.4938 23.561C32.8527 23.0234 32.3947 22.7229 32.2023 21.7844C32.1199 21.3835 32.1656 20.7639 32.239 20.4087C32.4038 19.6433 32.2206 19.1514 31.6803 18.7048C31.2406 18.3403 30.6819 18.2402 30.0682 18.2402C29.8392 18.2402 29.6287 18.1399 29.4729 18.0579C29.2164 17.9304 29.0059 17.6116 29.2073 17.2197C29.2714 17.0923 29.5829 16.7825 29.6561 16.7278C30.4896 16.2539 31.4513 16.4089 32.3397 16.7642C33.1641 17.1013 33.7869 17.7209 34.6844 18.5955C35.6003 19.6523 35.7651 19.9441 36.2872 20.7366C36.6995 21.3562 37.075 21.9939 37.3314 22.7229C37.4871 23.1785 37.2856 23.552 36.7452 23.7798Z"
      fill="#4D6BFE"
    />
  </svg>

  <!-- SiliconFlow / 硅基流动 图标 (官方 logo from LobeHub lobe-icons) -->
  <svg v-else-if="resolvedIcon === 'siliconflow'" viewBox="0 0 100 100" fill="none" class="model-logo-svg">
    <g transform="scale(4.1667)">
      <path
        d="M22.956 6.521H12.522c-.577 0-1.044.468-1.044 1.044v3.13c0 .577-.466 1.044-1.043 1.044H1.044c-.577 0-1.044.467-1.044 1.044v4.174C0 17.533.467 18 1.044 18h10.434c.577 0 1.044-.467 1.044-1.043v-3.13c0-.578.466-1.044 1.043-1.044h9.391c.577 0 1.044-.467 1.044-1.044V7.565c0-.576-.467-1.044-1.044-1.044z"
        fill="#6E29F6"
      />
    </g>
  </svg>

  <!-- OpenRouter 图标 -->
  <svg v-else-if="resolvedIcon === 'openrouter'" viewBox="0 0 100 100" fill="none" class="model-logo-svg">
    <defs>
      <linearGradient :id="openrouterGradientId" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" style="stop-color:#3B82F6;stop-opacity:1" />
        <stop offset="100%" style="stop-color:#8B5CF6;stop-opacity:1" />
      </linearGradient>
    </defs>
    <rect width="100" height="100" :fill="`url(#${openrouterGradientId})`" rx="20" />
    <circle cx="50" cy="50" r="30" stroke="white" stroke-width="3" fill="none" />
    <ellipse cx="50" cy="50" rx="12" ry="30" stroke="white" stroke-width="2.5" fill="none" />
    <line x1="20" y1="50" x2="80" y2="50" stroke="white" stroke-width="2.5" />
    <line x1="50" y1="20" x2="50" y2="80" stroke="white" stroke-width="2.5" />
    <path d="M 35 30 Q 50 35 65 30" stroke="white" stroke-width="2" fill="none" />
    <path d="M 35 70 Q 50 65 65 70" stroke="white" stroke-width="2" fill="none" />
  </svg>

  <!-- 自定义模型图标 -->
  <svg v-else-if="resolvedIcon === 'custom'" viewBox="0 0 100 100" fill="none" class="model-logo-svg">
    <defs>
      <linearGradient :id="customGradientId" x1="0%" y1="0%" x2="100%" y2="100%">
        <stop offset="0%" style="stop-color:#10B981;stop-opacity:1" />
        <stop offset="100%" style="stop-color:#059669;stop-opacity:1" />
      </linearGradient>
    </defs>
    <rect width="100" height="100" :fill="`url(#${customGradientId})`" rx="20" />
    <path d="M30 35 L50 25 L70 35 L70 65 L50 75 L30 65 Z" stroke="white" stroke-width="3" fill="none" />
    <path d="M50 25 L50 75" stroke="white" stroke-width="2" />
    <path d="M30 35 L70 65" stroke="white" stroke-width="2" />
    <path d="M70 35 L30 65" stroke="white" stroke-width="2" />
    <circle cx="50" cy="50" r="8" fill="white" />
  </svg>

  <!-- 其他图标显示 emoji/文本 -->
  <span v-else class="model-logo-emoji">{{ resolvedIcon }}</span>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  icon: {
    type: [String, Number],
    default: ''
  },
  modelId: {
    type: [String, Number],
    default: ''
  }
})

const resolvedIcon = computed(() => {
  const value = String(props.icon ?? '').trim()
  return value || 'custom'
})

const safeIdSuffix = computed(() => {
  const raw = String(props.modelId ?? '').trim() || String(props.icon ?? '').trim() || 'default'
  return raw.replace(/[^a-zA-Z0-9_-]/g, '_').slice(0, 24)
})

const openrouterGradientId = computed(() => `orGradient_${safeIdSuffix.value}`)
const customGradientId = computed(() => `customGradient_${safeIdSuffix.value}`)
</script>

<style scoped>
.model-logo-svg {
  width: 32px;
  height: 32px;
}

.model-logo-emoji {
  line-height: 1;
  font-size: 28px;
}
</style>
