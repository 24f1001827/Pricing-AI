<template>
  <AppShell
    section="Forecast Run"
    title="Updating Price Intelligence"
    subtitle="Analyzing historical demand, seasonal patterns, and stock levels across your catalog."
  >
    <template #actions>
      <n-button secondary @click="router.push({ name: 'dashboard' })">
        <template #icon><ArrowLeft :size="14" /></template>
        Back to Overview
      </n-button>
    </template>

    <div class="run-wrap">
      <Motion
        :initial="{ opacity: 0, scale: 0.97, y: 12 }"
        :animate="{ opacity: 1, scale: 1, y: 0 }"
        :transition="{ duration: 0.3 }"
      >
        <div class="run-card pi-surface">
          <!-- In Progress -->
          <template v-if="status === 'training' || status === 'pending'">
            <div class="pulse-ring"></div>
            <h2>{{ status === 'pending' ? 'Preparing your workspace data…' : 'Calculating optimal price recommendations…' }}</h2>
            <p class="run-sub">Yukti is simulating demand elasticity across your catalog. Usually completes in seconds.</p>

            <div class="step-checklist">
              <div class="step-row done">
                <span class="step-dot"><Check :size="12" /></span>
                <span>Reading order history &amp; business calendar events</span>
              </div>
              <div class="step-row active">
                <span class="step-dot">•</span>
                <span>Measuring price sensitivity &amp; demand response curves</span>
              </div>
              <div class="step-row">
                <span class="step-dot">3</span>
                <span>Generating safe price points &amp; restock runway alerts</span>
              </div>
            </div>
          </template>

          <!-- Completed -->
          <template v-else-if="status === 'completed'">
            <div class="done-badge">
              <Sparkles :size="13" />
              Forecast Ready
            </div>
            <h2>Price Recommendations Updated</h2>
            <p class="run-sub">Your interactive price simulator, demand outlook, and inventory alerts are ready.</p>

            <div v-if="jobData?.metrics" class="result-strip">
              <div class="res-cell">
                <span>Fit Score</span>
                <strong class="pi-mono">{{ Math.max(0, Math.round((jobData.metrics.r2 || 0) * 100)) }}%</strong>
              </div>
              <div class="res-cell">
                <span>Typical Daily Margin</span>
                <strong class="pi-mono">±{{ jobData.metrics.mae }} units/day</strong>
              </div>
            </div>

            <n-button
              type="primary"
              size="large"
              style="margin-top: 26px"
              @click="router.push({ name: 'predictions', params: { uniqueId } })"
            >
              Launch Price Simulator
            </n-button>
          </template>

          <!-- Failed -->
          <template v-else-if="status === 'failed'">
            <div class="fail-badge">Could Not Complete</div>
            <h2>Forecast Run Interrupted</h2>
            <p class="fail-box">{{ jobData?.error_message || 'Ensure you have sufficient order history and try again.' }}</p>
            <div style="display: flex; justify-content: center; gap: 10px; margin-top: 22px">
              <n-button @click="router.push({ name: 'orders' })">Review Orders</n-button>
              <n-button type="primary" @click="router.push({ name: 'dashboard' })">Back to Overview</n-button>
            </div>
          </template>
        </div>
      </Motion>
    </div>
  </AppShell>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { Motion } from 'motion-v'
import { toast } from 'vue-sonner'
import { ArrowLeft, Check, Sparkles } from 'lucide-vue-next'
import { NButton } from 'naive-ui'
import { useTrainingStore } from '@/stores/training'
import AppShell from '@/components/AppShell.vue'

const router = useRouter()
const route = useRoute()
const trainingStore = useTrainingStore()

const uniqueId = route.params.uniqueId
const status = ref('pending')
const jobData = ref(null)
let pollInterval = null

onMounted(() => {
  pollStatus()
  pollInterval = setInterval(pollStatus, 2200)
})

onUnmounted(() => {
  clearInterval(pollInterval)
})

async function pollStatus() {
  try {
    const result = await trainingStore.getStatus(uniqueId)
    jobData.value = result
    status.value = result.status
    if (status.value === 'completed') {
      clearInterval(pollInterval)
      toast.success('Price forecast ready!')
    } else if (status.value === 'failed') {
      clearInterval(pollInterval)
      toast.error('Forecast run could not complete')
    }
  } catch (error) {
    console.error('Failed to fetch forecast status', error)
  }
}
</script>

<style scoped>
.run-wrap {
  max-width: 580px;
  margin: 28px auto 0;
}

.run-card {
  padding: 46px 38px;
  text-align: center;
}

.run-card h2 {
  font-size: 22px;
  font-weight: 700;
  margin-bottom: 6px;
}

.run-sub {
  font-size: 13.5px;
  color: var(--ink-3);
  max-width: 430px;
  margin: 0 auto;
}

.pulse-ring {
  width: 44px;
  height: 44px;
  border: 3px solid var(--hairline-strong);
  border-top-color: var(--brand);
  border-radius: 50%;
  animation: spin 0.9s linear infinite;
  margin: 0 auto 20px;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.step-checklist {
  margin-top: 26px;
  text-align: left;
  border: 1px solid var(--hairline);
  border-radius: var(--radius-sm);
  background: var(--bg-subtle);
  padding: 14px 16px;
  display: flex;
  flex-direction: column;
  gap: 11px;
}

.step-row {
  display: flex;
  align-items: center;
  gap: 10px;
  font-size: 13px;
  color: var(--ink-3);
}

.step-row.done {
  color: var(--ink-2);
}

.step-row.active {
  color: var(--ink);
  font-weight: 600;
}

.step-dot {
  width: 22px;
  height: 22px;
  border-radius: 50%;
  background: var(--surface);
  border: 1px solid var(--hairline-strong);
  display: grid;
  place-items: center;
  font-size: 11px;
  font-weight: 700;
}

.step-row.done .step-dot {
  background: var(--pos-soft);
  border-color: var(--brand-border);
  color: var(--pos);
}

.step-row.active .step-dot {
  background: var(--brand-solid);
  border-color: var(--brand);
  color: #ffffff;
}

.done-badge,
.fail-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 5px 13px;
  border-radius: 999px;
  font-size: 12px;
  font-weight: 650;
  margin-bottom: 14px;
}

.done-badge {
  background: var(--pos-soft);
  border: 1px solid var(--brand-border);
  color: var(--pos);
}

.fail-badge {
  background: var(--danger-soft);
  border: 1px solid var(--danger-border);
  color: var(--danger);
}

.result-strip {
  margin-top: 22px;
  display: inline-grid;
  grid-template-columns: 1fr 1fr;
  border: 1px solid var(--hairline);
  border-radius: var(--radius-sm);
  background: var(--bg-subtle);
  overflow: hidden;
}

.res-cell {
  padding: 13px 24px;
  border-right: 1px solid var(--hairline);
}

.res-cell:last-child {
  border-right: 0;
}

.res-cell span {
  display: block;
  font-size: 11px;
  color: var(--ink-3);
  margin-bottom: 3px;
}

.res-cell strong {
  font-size: 17px;
  color: var(--ink);
}

.fail-box {
  margin-top: 14px;
  padding: 12px 16px;
  border-radius: var(--radius-sm);
  background: var(--danger-soft);
  border: 1px solid var(--danger-border);
  color: var(--danger);
  font-size: 13px;
}
</style>
