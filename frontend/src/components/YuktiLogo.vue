<template>
  <span class="yukti-logo" :class="`size-${size}`">
    <svg
      class="yukti-mark"
      :width="px"
      :height="px"
      viewBox="0 0 32 32"
      fill="none"
      aria-hidden="true"
    >
      <defs>
        <linearGradient :id="gradId" x1="0" y1="0" x2="32" y2="32" gradientUnits="userSpaceOnUse">
          <stop offset="0%" stop-color="#128361" />
          <stop offset="100%" stop-color="#0a543d" />
        </linearGradient>
      </defs>
      <rect width="32" height="32" rx="8.5" :fill="`url(#${gradId})`" />
      <rect x="0.5" y="0.5" width="31" height="31" rx="8" stroke="white" stroke-opacity="0.16" />
      <path
        d="M8.75 10.5L16 17.75L23.25 10.5"
        stroke="white"
        stroke-width="2.6"
        stroke-linecap="round"
        stroke-linejoin="round"
      />
      <path d="M16 17.75V24.25" stroke="white" stroke-width="2.6" stroke-linecap="round" />
      <circle cx="16" cy="8.25" r="2.15" fill="#9ef0cf" />
    </svg>

    <span v-if="showWordmark" class="yukti-word-wrap">
      <span class="yukti-word">Yukti</span>
      <span v-if="subtitle" class="yukti-sub">{{ subtitle }}</span>
    </span>
  </span>
</template>

<script setup>
import { computed, useId } from 'vue'

const props = defineProps({
  size: { type: String, default: 'md' }, // sm | md | lg
  showWordmark: { type: Boolean, default: true },
  subtitle: { type: String, default: '' },
})

const gradId = `yukti-${useId()}`

const px = computed(() => {
  if (props.size === 'sm') return 22
  if (props.size === 'lg') return 34
  return 28
})
</script>

<style scoped>
.yukti-logo {
  display: inline-flex;
  align-items: center;
  gap: 9px;
  line-height: 1;
}

.yukti-logo.size-sm {
  gap: 7px;
}

.yukti-mark {
  flex-shrink: 0;
  box-shadow: 0 1px 3px rgba(10, 84, 61, 0.24);
  border-radius: 26%;
}

.yukti-word-wrap {
  display: flex;
  flex-direction: column;
  text-align: left;
}

.yukti-word {
  font-family: var(--font-display);
  font-size: 15.5px;
  font-weight: 800;
  letter-spacing: -0.035em;
  color: var(--ink);
  line-height: 1.1;
}

.size-sm .yukti-word {
  font-size: 13px;
}

.size-lg .yukti-word {
  font-size: 18px;
}

.yukti-sub {
  margin-top: 2px;
  font-family: var(--font-sans);
  font-size: 10.5px;
  font-weight: 500;
  color: var(--ink-3);
  letter-spacing: 0;
}
</style>
