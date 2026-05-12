import { ref } from 'vue'
import { hexToRgb, normalizeHex, rgbaString, rotateHue, shiftLightness } from '../utils/color'

const THEME_KEY = 'theme'
const ACCENT_KEY = 'accentColor'

const currentTheme = ref(localStorage.getItem(THEME_KEY) || 'light')
const currentAccentColor = ref(localStorage.getItem(ACCENT_KEY) || '#667eea')

const getEffectiveTheme = (theme) => {
  if (theme !== 'system') return theme
  return window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light'
}

const applyBaseTheme = (effectiveTheme) => {
  const root = document.documentElement

  if (effectiveTheme === 'dark') {
    root.style.setProperty('--bg-primary', '#1a1a1a')
    root.style.setProperty('--bg-secondary', '#2d2d2d')
    root.style.setProperty('--bg-tertiary', '#3a3a3a')
    root.style.setProperty('--text-primary', '#ffffff')
    root.style.setProperty('--text-secondary', '#b0b0b0')
    root.style.setProperty('--text-tertiary', '#808080')
    root.style.setProperty('--border-color', '#404040')
    root.style.setProperty('--hover-bg', '#404040')
    root.style.setProperty('--input-bg', '#2d2d2d')
    root.style.setProperty('--shadow', 'rgba(0, 0, 0, 0.5)')
    root.style.setProperty('--user-message-bg', '#1e3a5f')
    root.style.setProperty('--scrollbar-thumb', '#555')
    root.style.setProperty('--scrollbar-thumb-hover', '#666')
  } else {
    root.style.setProperty('--bg-primary', '#ffffff')
    root.style.setProperty('--bg-secondary', '#f5f5f5')
    root.style.setProperty('--bg-tertiary', '#fafafa')
    root.style.setProperty('--text-primary', '#333333')
    root.style.setProperty('--text-secondary', '#666666')
    root.style.setProperty('--text-tertiary', '#999999')
    root.style.setProperty('--border-color', '#e5e5e5')
    root.style.setProperty('--hover-bg', '#f5f5f5')
    root.style.setProperty('--input-bg', '#ffffff')
    root.style.setProperty('--shadow', 'rgba(0, 0, 0, 0.1)')
    root.style.setProperty('--user-message-bg', '#E3F2FD')
    root.style.setProperty('--scrollbar-thumb', '#ddd')
    root.style.setProperty('--scrollbar-thumb-hover', '#ccc')
  }
}

const applyAccent = (accentHex, effectiveTheme) => {
  const root = document.documentElement
  const normalized = normalizeHex(accentHex) || '#667eea'

  const secondary = rotateHue(normalized, 28) || normalized
  const tertiary = rotateHue(normalized, 65) || secondary
  const rgb = hexToRgb(normalized)
  const rgb2 = hexToRgb(secondary)
  const rgb3 = hexToRgb(tertiary)

  const hover = shiftLightness(normalized, effectiveTheme === 'dark' ? 0.08 : -0.08) || normalized
  const active = shiftLightness(normalized, effectiveTheme === 'dark' ? 0.14 : -0.14) || normalized
  const bgAlpha = effectiveTheme === 'dark' ? 0.22 : 0.12
  const ringAlpha = effectiveTheme === 'dark' ? 0.35 : 0.18

  root.style.setProperty('--accent-color', normalized)
  root.style.setProperty('--accent-color-2', secondary)
  root.style.setProperty('--accent-color-3', tertiary)
  if (rgb) root.style.setProperty('--accent-rgb', `${rgb.r}, ${rgb.g}, ${rgb.b}`)
  if (rgb2) root.style.setProperty('--accent-2-rgb', `${rgb2.r}, ${rgb2.g}, ${rgb2.b}`)
  if (rgb3) root.style.setProperty('--accent-3-rgb', `${rgb3.r}, ${rgb3.g}, ${rgb3.b}`)
  root.style.setProperty('--accent-hover', hover)
  root.style.setProperty('--accent-active', active)
  root.style.setProperty('--accent-bg', rgbaString(normalized, bgAlpha) || 'rgba(102, 126, 234, 0.12)')
  root.style.setProperty('--focus-ring', rgbaString(normalized, ringAlpha) || 'rgba(102, 126, 234, 0.18)')
}

export const initTheme = () => {
  const applyAll = () => {
    const effective = getEffectiveTheme(currentTheme.value)
    applyBaseTheme(effective)
    applyAccent(currentAccentColor.value, effective)
  }

  applyAll()

  if (!window?.matchMedia) return

  const mql = window.matchMedia('(prefers-color-scheme: dark)')
  const handler = () => {
    if (currentTheme.value === 'system') applyAll()
  }

  if (typeof mql.addEventListener === 'function') {
    mql.addEventListener('change', handler)
  } else if (typeof mql.addListener === 'function') {
    mql.addListener(handler)
  }
}

export const useTheme = () => {
  const setTheme = (theme) => {
    currentTheme.value = theme
    localStorage.setItem(THEME_KEY, theme)
    const effective = getEffectiveTheme(theme)
    applyBaseTheme(effective)
    applyAccent(currentAccentColor.value, effective)
  }

  const setAccentColor = (hex) => {
    const normalized = normalizeHex(hex)
    if (!normalized) return
    currentAccentColor.value = normalized
    localStorage.setItem(ACCENT_KEY, normalized)
    const effective = getEffectiveTheme(currentTheme.value)
    applyAccent(normalized, effective)
  }

  return {
    currentTheme,
    currentAccentColor,
    setTheme,
    setAccentColor
  }
}
