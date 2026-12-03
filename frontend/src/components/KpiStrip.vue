<template>
  <section class="kpi-strip" :style="{ '--cols': items.length }">
    <div v-for="(item, idx) in items" :key="idx" class="kpi-cell">
      <div class="kpi-top">
        <span class="kpi-label">{{ item.label }}</span>
        <span v-if="item.badge" class="kpi-badge" :class="item.tone || 'neutral'">{{ item.badge }}</span>
      </div>
      <div class="kpi-value pi-tabular" :class="{ mono: item.mono !== false }">
        {{ item.value }}
      </div>
      <p v-if="item.sub" class="kpi-sub" :class="item.tone || ''">{{ item.sub }}</p>
    </div>
  </section>
</template>

<script setup>
defineProps({
  items: {
    type: Array,
    required: true,
  },
})
</script>

<style scoped>
.kpi-strip {
  display: grid;
  grid-template-columns: repeat(var(--cols, 4), minmax(0, 1fr));
  background: var(--surface);
  border: 1px solid var(--hairline);
  border-radius: var(--radius-md);
  box-shadow: var(--shadow-xs);
  overflow: hidden;
  margin-bottom: 22px;
}

.kpi-cell {
  padding: 18px 22px;
  border-right: 1px solid var(--hairline);
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  min-width: 0;
}

.kpi-cell:last-child {
  border-right: 0;
}

.kpi-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 8px;
}

.kpi-label {
  font-size: 11.5px;
  font-weight: 600;
  color: var(--ink-3);
  letter-spacing: -0.005em;
}

.kpi-badge {
  font-size: 10.5px;
  font-weight: 650;
  padding: 2px 7px;
  border-radius: 999px;
  background: var(--bg-subtle);
  color: var(--ink-2);
  white-space: nowrap;
}

.kpi-badge.pos {
  background: var(--pos-soft);
  color: var(--pos);
}

.kpi-badge.warn {
  background: var(--warn-soft);
  color: var(--warn);
}

.kpi-badge.danger {
  background: var(--danger-soft);
  color: var(--danger);
}

.kpi-value {
  font-family: var(--font-display);
  font-size: 24px;
  font-weight: 700;
  letter-spacing: -0.03em;
  color: var(--ink);
  line-height: 1.15;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.kpi-sub {
  margin-top: 6px;
  font-size: 12px;
  color: var(--ink-3);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.kpi-sub.pos {
  color: var(--pos);
  font-weight: 550;
}

.kpi-sub.warn {
  color: var(--warn);
  font-weight: 550;
}

.kpi-sub.danger {
  color: var(--danger);
  font-weight: 550;
}

@media (max-width: 960px) {
  .kpi-strip {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
  .kpi-cell:nth-child(2n) {
    border-right: 0;
  }
  .kpi-cell:nth-child(-n + 2) {
    border-bottom: 1px solid var(--hairline);
  }
}

@media (max-width: 520px) {
  .kpi-strip {
    grid-template-columns: 1fr;
  }
  .kpi-cell {
    border-right: 0;
    border-bottom: 1px solid var(--hairline);
  }
  .kpi-cell:last-child {
    border-bottom: 0;
  }
}
</style>
