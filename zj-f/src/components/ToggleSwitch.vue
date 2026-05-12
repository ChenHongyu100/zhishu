<template>
  <label
    class="switch"
    :class="{ disabled }"
    role="switch"
    :aria-checked="modelValue"
    :aria-label="ariaLabel"
    tabindex="0"
    @keydown.space.prevent="handleToggle"
    @keydown.enter.prevent="handleToggle"
  >
    <input
      type="checkbox"
      :checked="modelValue"
      :disabled="disabled"
      tabindex="-1"
      @change="handleToggle"
    />
    <span class="slider"></span>
  </label>
</template>

<script setup>
const props = defineProps({
  modelValue: {
    type: Boolean,
    default: false
  },
  disabled: {
    type: Boolean,
    default: false
  },
  ariaLabel: {
    type: String,
    default: ''
  }
})

const emit = defineEmits(['toggle'])

const handleToggle = () => {
  if (props.disabled) return
  emit('toggle')
}
</script>

<style scoped>
/* The switch - the box around the slider */
.switch {
  font-size: 17px;
  position: relative;
  display: inline-block;
  width: 3.5em;
  height: 2em;
}

.switch.disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

/* Hide default HTML checkbox */
.switch input {
  opacity: 0;
  width: 1px;
  height: 1px;
  position: absolute;
}

/* The slider */
.slider {
  position: absolute;
  cursor: pointer;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background-color: var(--bg-primary);
  border: 1px solid var(--border-color);
  transition: 0.4s;
  border-radius: 30px;
}

.switch.disabled .slider {
  cursor: not-allowed;
}

.slider:before {
  position: absolute;
  content: '';
  height: 1.4em;
  width: 1.4em;
  border-radius: 20px;
  left: 0.27em;
  bottom: 0.25em;
  background-color: var(--text-tertiary);
  transition: 0.4s;
}

input:checked + .slider {
  background-color: var(--accent-color);
  border: 1px solid var(--accent-color);
}

input:focus + .slider {
  box-shadow: 0 0 0 3px var(--focus-ring);
}

input:checked + .slider:before {
  transform: translateX(1.4em);
  background-color: #fff;
}
</style>
