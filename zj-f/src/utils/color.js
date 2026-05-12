const clamp01 = (value) => Math.min(1, Math.max(0, value))

export const normalizeHex = (hex) => {
  if (!hex) return null
  let value = String(hex).trim()
  if (!value.startsWith('#')) value = `#${value}`
  const short = /^#([0-9a-fA-F]{3})$/
  const full = /^#([0-9a-fA-F]{6})$/
  if (short.test(value)) {
    const [, rgb] = value.match(short)
    return `#${rgb.split('').map((c) => c + c).join('')}`.toLowerCase()
  }
  if (full.test(value)) return value.toLowerCase()
  return null
}

export const hexToRgb = (hex) => {
  const normalized = normalizeHex(hex)
  if (!normalized) return null
  const r = parseInt(normalized.slice(1, 3), 16)
  const g = parseInt(normalized.slice(3, 5), 16)
  const b = parseInt(normalized.slice(5, 7), 16)
  return { r, g, b }
}

export const rgbToHex = ({ r, g, b }) => {
  const toHex = (n) => Math.round(Math.min(255, Math.max(0, n))).toString(16).padStart(2, '0')
  return `#${toHex(r)}${toHex(g)}${toHex(b)}`
}

export const rgbToHsl = ({ r, g, b }) => {
  const rn = r / 255
  const gn = g / 255
  const bn = b / 255
  const max = Math.max(rn, gn, bn)
  const min = Math.min(rn, gn, bn)
  const delta = max - min

  let h = 0
  let s = 0
  const l = (max + min) / 2

  if (delta !== 0) {
    s = delta / (1 - Math.abs(2 * l - 1))
    if (max === rn) h = ((gn - bn) / delta) % 6
    else if (max === gn) h = (bn - rn) / delta + 2
    else h = (rn - gn) / delta + 4
    h *= 60
    if (h < 0) h += 360
  }

  return { h, s, l }
}

export const hslToRgb = ({ h, s, l }) => {
  const c = (1 - Math.abs(2 * l - 1)) * s
  const hp = ((h % 360) + 360) % 360 / 60
  const x = c * (1 - Math.abs((hp % 2) - 1))

  let r1 = 0
  let g1 = 0
  let b1 = 0
  if (hp >= 0 && hp < 1) [r1, g1, b1] = [c, x, 0]
  else if (hp >= 1 && hp < 2) [r1, g1, b1] = [x, c, 0]
  else if (hp >= 2 && hp < 3) [r1, g1, b1] = [0, c, x]
  else if (hp >= 3 && hp < 4) [r1, g1, b1] = [0, x, c]
  else if (hp >= 4 && hp < 5) [r1, g1, b1] = [x, 0, c]
  else [r1, g1, b1] = [c, 0, x]

  const m = l - c / 2
  return {
    r: (r1 + m) * 255,
    g: (g1 + m) * 255,
    b: (b1 + m) * 255
  }
}

export const rgbaString = (hex, alpha) => {
  const rgb = hexToRgb(hex)
  if (!rgb) return null
  const a = clamp01(alpha)
  return `rgba(${rgb.r}, ${rgb.g}, ${rgb.b}, ${a})`
}

export const rotateHue = (hex, degrees) => {
  const rgb = hexToRgb(hex)
  if (!rgb) return null
  const hsl = rgbToHsl(rgb)
  const next = { ...hsl, h: (hsl.h + degrees) % 360 }
  return rgbToHex(hslToRgb(next))
}

export const shiftLightness = (hex, delta) => {
  const rgb = hexToRgb(hex)
  if (!rgb) return null
  const hsl = rgbToHsl(rgb)
  const next = { ...hsl, l: clamp01(hsl.l + delta) }
  return rgbToHex(hslToRgb(next))
}

