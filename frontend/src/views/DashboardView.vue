<template>
  <AppShell
    section="Overview"
    :title="`Good ${timeOfDay}, ${firstName}`"
    subtitle="Live revenue telemetry, stockout watch, and pricing intelligence across your catalog."
  >
    <template #actions>
      <n-button
        v-if="latestCompletedJob"
        secondary
        @click="router.push({ name: 'predictions', params: { uniqueId: latestCompletedJob.unique_id } })"
      >
        <template #icon><TrendingUp :size="15" /></template>
        Price Simulator
      </n-button>
      <n-button
        v-if="authStore.canManage"
        type="primary"
        :loading="isTraining"
        @click="startTraining"
      >
        <template #icon><Sparkles :size="15" /></template>
        Refresh Price Forecast
      </n-button>
    </template>

    <div v-if="retrainSuggestion?.should_retrain" class="pi-banner warn">
      <div class="banner-flex">
        <AlertTriangle :size="16" />
        <span>
          <strong>Forecast refresh recommended</strong> — New sales shifts detected ({{ retrainSuggestion.triggers.join(', ') }}).
        </span>
      </div>
      <n-button v-if="authStore.canManage" size="small" type="warning" @click="startTraining">Refresh Now</n-button>
    </div>

    <div v-if="inventoryAlertCount > 0" class="pi-banner info">
      <div class="banner-flex">
        <Layers :size="16" />
        <span>
          <strong>{{ inventoryAlertCount }} product(s) running low</strong> — Approaching reorder point or stockout window.
        </span>
      </div>
      <n-button size="small" @click="router.push('/inventory')">Review Stock</n-button>
    </div>

    <!-- Animated KPI Strip -->
    <KpiStrip :items="kpiItems" />

    <!-- Main 2-Column Stage -->
    <div class="dash-stage">
      <!-- Left: Interactive ECharts Revenue Pulse -->
      <Motion
        :initial="{ opacity: 0, y: 12 }"
        :animate="{ opacity: 1, y: 0 }"
        :transition="{ duration: 0.3, delay: 0.08 }"
      >
        <section class="pi-surface-pad">
          <div class="pi-section-head">
            <div>
              <div class="section-eyebrow">TELEMETRY</div>
              <h2 class="pi-section-title">Revenue &amp; Margin Pulse</h2>
              <p class="pi-section-sub">Interactive sales performance across recorded orders — hover to inspect periods</p>
            </div>
            <div class="seg-group">
              <button
                v-for="g in ['daily', 'weekly', 'monthly']"
                :key="g"
                class="seg-btn"
                :class="{ active: granularity === g }"
                @click="changeGranularity(g)"
              >
                {{ g.charAt(0).toUpperCase() + g.slice(1) }}
              </button>
            </div>
          </div>

          <div v-if="!trendRows.length" class="empty-chart">
            <div class="empty-icon"><TrendingUp :size="22" /></div>
            <p class="empty-title">No sales recorded yet</p>
            <p class="empty-sub">Import a CSV or log your first order to unlock interactive revenue curves and price recommendations.</p>
            <n-button size="small" type="primary" style="margin-top: 14px" @click="router.push('/orders')">
              Import Sales Data
            </n-button>
          </div>
          <YuktiChart v-else :option="trendChartOption" height="295px" />

          <!-- Nightly Forecast Track Record -->
          <div v-if="evaluations.length" class="track-strip">
            <div class="track-head">
              <span>Recent Forecast Accuracy</span>
              <span class="track-caption">Predicted vs. actual daily unit sales</span>
            </div>
            <div class="track-grid">
              <div v-for="ev in evaluations.slice(0, 3)" :key="ev.id" class="track-cell">
                <span class="pi-mono track-date">{{ ev.date }}</span>
                <span v-if="ev.skipped" class="track-muted">Store closed</span>
                <span v-else class="pi-tabular track-vals">
                  {{ ev.predicted_units?.toFixed(0) }} est. · {{ ev.actual_units }} sold
                  <em v-if="ev.error != null" class="track-acc">
                    {{ Math.round((1 - Math.min(ev.error, 1)) * 100) }}% match
                  </em>
                </span>
              </div>
            </div>
          </div>
        </section>
      </Motion>

      <!-- Right: Workspace Launchpad & Forecast Runs -->
      <div class="dash-side">
        <Motion
          :initial="{ opacity: 0, y: 12 }"
          :animate="{ opacity: 1, y: 0 }"
          :transition="{ duration: 0.3, delay: 0.14 }"
        >
          <section class="pi-surface-pad">
            <div class="pi-section-head" style="margin-bottom: 12px">
              <h2 class="pi-section-title">Workspace Launchpad</h2>
              <button class="cmd-hint" @click="uiStore.commandOpen = true">
                <Command :size="11" /> K
              </button>
            </div>
            <div class="nav-cards">
              <button class="nav-row" @click="router.push('/products')">
                <div class="nav-row-icon"><Package :size="16" /></div>
                <div class="nav-row-body">
                  <strong>Product Catalog</strong>
                  <span>Base prices, price limits &amp; supplier lead times</span>
                </div>
                <ArrowRight :size="14" class="nav-row-arrow" />
              </button>

              <button class="nav-row" @click="router.push('/inventory')">
                <div class="nav-row-icon"><Layers :size="16" /></div>
                <div class="nav-row-body">
                  <strong>Inventory Health</strong>
                  <span>Days of stock remaining &amp; suggested reorder sizes</span>
                </div>
                <ArrowRight :size="14" class="nav-row-arrow" />
              </button>

              <button class="nav-row" @click="router.push('/ab-tests')">
                <div class="nav-row-icon"><FlaskConical :size="16" /></div>
                <div class="nav-row-body">
                  <strong>Price Experiments</strong>
                  <span>Live Option A vs. Option B revenue lift tests</span>
                </div>
                <ArrowRight :size="14" class="nav-row-arrow" />
              </button>

              <button class="nav-row" @click="router.push('/reports')">
                <div class="nav-row-icon"><FileText :size="16" /></div>
                <div class="nav-row-body">
                  <strong>Executive Reports</strong>
                  <span>Scheduled digests &amp; one-click PDF exports</span>
                </div>
                <ArrowRight :size="14" class="nav-row-arrow" />
              </button>
            </div>
          </section>
        </Motion>

        <Motion
          :initial="{ opacity: 0, y: 12 }"
          :animate="{ opacity: 1, y: 0 }"
          :transition="{ duration: 0.3, delay: 0.2 }"
        >
          <section class="pi-surface-pad">
            <div class="pi-section-head" style="margin-bottom: 10px">
              <h2 class="pi-section-title">Price Forecast Runs</h2>
              <n-tag v-if="latestJob" :type="statusType(latestJob.status)" size="small" round>
                {{ statusLabel(latestJob.status) }}
              </n-tag>
            </div>

            <div v-if="!trainingJobs.length" class="empty-runs">
              No forecasts generated yet. Record at least 20 order items, then click <strong>Refresh Price Forecast</strong>.
            </div>

            <div v-else class="run-list">
              <div v-for="(job, idx) in trainingJobs.slice(0, 4)" :key="job.unique_id" class="run-row">
                <div>
                  <p class="run-title">
                    Forecast #{{ trainingJobs.length - idx }}
                    <span v-if="job.metrics?.r2 != null" class="fit-pill pi-mono">
                      {{ Math.max(0, Math.round(job.metrics.r2 * 100)) }}% fit score
                    </span>
                  </p>
                  <p class="run-meta">{{ formatDate(job.created_at) }} · {{ formatTrigger(job.trigger) }}</p>
                </div>
                <div class="run-actions">
                  <n-button
                    v-if="job.status === 'completed'"
                    size="tiny"
                    type="primary"
                    secondary
                    @click="router.push({ name: 'predictions', params: { uniqueId: job.unique_id } })"
                  >
                    Simulate
                  </n-button>
                  <n-button
                    v-else-if="job.status === 'training' || job.status === 'pending'"
                    size="tiny"
                    @click="router.push({ name: 'training', params: { uniqueId: job.unique_id } })"
                  >
                    Live Progress
                  </n-button>
                  <n-tag v-else type="error" size="tiny">Failed</n-tag>
                </div>
              </div>
            </div>
          </section>
        </Motion>
      </div>
    </div>
  </AppShell>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { Motion } from 'motion-v'
import { toast } from 'vue-sonner'
import { NButton, NTag } from 'naive-ui'
import {
  AlertTriangle,
  ArrowRight,
  Command,
  FileText,
  FlaskConical,
  Layers,
  Package,
  Sparkles,
  TrendingUp,
} from 'lucide-vue-next'
import { useAuthStore } from '@/stores/auth'
import { useOrdersStore } from '@/stores/orders'
import { useProductsStore } from '@/stores/products'
import { useTrainingStore } from '@/stores/training'
import { useUiStore } from '@/stores/ui'
import AppShell from '@/components/AppShell.vue'
import KpiStrip from '@/components/KpiStrip.vue'
import YuktiChart from '@/components/YuktiChart.vue'
import api from '@/services/api'

const router = useRouter()
const authStore = useAuthStore()
const ordersStore = useOrdersStore()
const productsStore = useProductsStore()
const trainingStore = useTrainingStore()
const uiStore = useUiStore()

const summary = ref(null)
const trainingJobs = ref([])
const evaluations = ref([])
const inventoryItems = ref([])
const retrainSuggestion = ref(null)
const trendRows = ref([])
const granularity = ref('daily')
const isTraining = ref(false)

const firstName = computed(() => authStore.user?.name?.split(' ')[0] || 'there')
const latestJob = computed(() => trainingJobs.value[0] || null)
const latestCompletedJob = computed(() => trainingJobs.value.find((j) => j.status === 'completed') || null)
const inventoryAlertCount = computed(
  () => inventoryItems.value.filter((i) => i.stock_status === 'stockout_risk' || i.stock_status === 'reorder_now').length
)

const timeOfDay = computed(() => {
  const h = new Date().getHours()
  if (h < 12) return 'morning'
  if (h < 17) return 'afternoon'
  return 'evening'
})

const kpiItems = computed(() => {
  const rev = summary.value?.total_revenue ?? 0
  const orders = summary.value?.total_orders ?? 0
  const prods = summary.value?.products?.length ?? 0
  const range = summary.value?.date_range
    ? `${summary.value.date_range.start} → ${summary.value.date_range.end}`
    : 'No sales yet'

  const base = [
    {
      label: 'Gross Revenue',
      value: `$${Number(rev).toLocaleString('en-US', { maximumFractionDigits: 0 })}`,
      badge: orders > 0 ? 'Live' : null,
      tone: 'pos',
      sub: range,
    },
    {
      label: 'Total Orders',
      value: Number(orders).toLocaleString('en-US'),
      sub: orders > 0 ? `Avg. $${(rev / orders).toFixed(2)} basket` : 'Awaiting first order',
    },
  ]

  if (!authStore.isEmployee && summary.value?.total_profit != null) {
    const prof = summary.value.total_profit
    const margin = rev > 0 ? Math.round((prof / rev) * 100) : 0
    base.push({
      label: 'Net Profit',
      value: `$${Number(prof).toLocaleString('en-US', { maximumFractionDigits: 0 })}`,
      badge: rev > 0 ? `${margin}% margin` : null,
      tone: margin >= 25 ? 'pos' : 'neutral',
      sub: 'After unit costs',
    })
  } else {
    base.push({
      label: 'Unique Buyers',
      value: Number(summary.value?.unique_customers ?? 0).toLocaleString('en-US'),
      sub: 'Distinct customer accounts',
    })
  }

  base.push({
    label: 'Active Catalog',
    value: `${prods} SKUs`,
    badge: inventoryAlertCount.value > 0 ? `${inventoryAlertCount.value} low stock` : 'Healthy',
    tone: inventoryAlertCount.value > 0 ? 'warn' : 'pos',
    sub: latestCompletedJob.value ? 'Price intelligence active' : 'No forecast run yet',
  })

  return base
})

const trendChartOption = computed(() => {
  const showProfit = !authStore.isEmployee && trendRows.value.some((r) => r.profit != null)
  const series = [
    {
      name: 'Revenue',
      type: 'line',
      smooth: 0.35,
      symbol: 'circle',
      symbolSize: 6,
      showSymbol: trendRows.value.length <= 14,
      data: trendRows.value.map((r) => Number(r.revenue || 0)),
      lineStyle: { width: 2.5, color: '#10b981' },
      itemStyle: { color: '#10b981' },
      areaStyle: {
        color: {
          type: 'linear',
          x: 0,
          y: 0,
          x2: 0,
          y2: 1,
          colorStops: [
            { offset: 0, color: 'rgba(16, 185, 129, 0.32)' },
            { offset: 1, color: 'rgba(16, 185, 129, 0.0)' },
          ],
        },
      },
    },
  ]

  if (showProfit) {
    series.push({
      name: 'Net Profit',
      type: 'line',
      smooth: 0.35,
      symbol: 'none',
      data: trendRows.value.map((r) => Number(r.profit || 0)),
      lineStyle: { width: 2, type: 'dashed', color: '#6366f1' },
      itemStyle: { color: '#6366f1' },
    })
  }

  return {
    legend: showProfit ? { show: true } : undefined,
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: trendRows.value.map((r) => r.period),
    },
    yAxis: {
      type: 'value',
      axisLabel: {
        formatter: (v) => `$${Number(v).toLocaleString()}`,
      },
    },
    series,
  }
})

function statusType(status) {
  return { completed: 'success', training: 'warning', failed: 'error', pending: 'default' }[status] || 'default'
}

function statusLabel(status) {
  return { completed: 'Ready', training: 'Running', failed: 'Failed', pending: 'Queued' }[status] || status
}

function formatTrigger(trigger) {
  if (!trigger || trigger === 'manual') return 'Manual refresh'
  return 'Scheduled refresh'
}

function formatDate(dt) {
  return new Date(dt).toLocaleDateString('en-US', { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' })
}

async function changeGranularity(g) {
  granularity.value = g
  await loadTrend()
}

async function loadTrend() {
  try {
    const res = await api.get(`/orders/aggregated?granularity=${granularity.value}`)
    trendRows.value = res.data || []
  } catch {
    trendRows.value = []
  }
}

onMounted(async () => {
  await authStore.fetchUser()
  const [sumRes, jobsRes, evalRes, invRes] = await Promise.allSettled([
    ordersStore.fetchSummary(),
    trainingStore.fetchHistory(),
    trainingStore.fetchEvaluations(),
    productsStore.fetchInventorySummary(),
    loadTrend(),
  ])
  if (sumRes.status === 'fulfilled') summary.value = sumRes.value
  if (jobsRes.status === 'fulfilled') trainingJobs.value = jobsRes.value
  if (evalRes.status === 'fulfilled') evaluations.value = evalRes.value
  if (invRes.status === 'fulfilled') inventoryItems.value = invRes.value?.items || []

  try {
    retrainSuggestion.value = await trainingStore.checkRetrain()
  } catch {
    retrainSuggestion.value = null
  }
})

async function startTraining() {
  isTraining.value = true
  try {
    const job = await trainingStore.startTraining()
    toast.success('Price forecast started — analyzing catalog sales patterns.')
    router.push({ name: 'training', params: { uniqueId: job.unique_id } })
  } catch (err) {
    toast.error(err.response?.data?.detail || 'Could not start forecast run')
    isTraining.value = false
  }
}
</script>

<style scoped>
.banner-flex {
  display: flex;
  align-items: center;
  gap: 10px;
}

.dash-stage {
  display: grid;
  grid-template-columns: minmax(0, 1.58fr) minmax(320px, 1fr);
  gap: 20px;
  align-items: start;
}

.dash-side {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.section-eyebrow {
  font-family: var(--font-mono);
  font-size: 10px;
  font-weight: 600;
  letter-spacing: 0.1em;
  color: var(--brand);
  margin-bottom: 3px;
}

.seg-group {
  display: inline-flex;
  padding: 3px;
  border-radius: 9px;
  background: var(--bg-subtle);
  border: 1px solid var(--hairline);
  gap: 2px;
}

.seg-btn {
  border: 0;
  background: transparent;
  color: var(--ink-3);
  font-size: 12px;
  font-weight: 600;
  padding: 5px 11px;
  border-radius: 6px;
  cursor: pointer;
  transition: all 0.15s ease;
}

.seg-btn:hover {
  color: var(--ink);
}

.seg-btn.active {
  background: var(--surface-raised);
  color: var(--ink);
  box-shadow: var(--shadow-xs);
}

.empty-chart {
  height: 260px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  background: var(--bg-subtle);
  border: 1px dashed var(--hairline-strong);
  border-radius: var(--radius-sm);
  padding: 24px;
}

.empty-icon {
  width: 42px;
  height: 42px;
  border-radius: 10px;
  background: var(--brand-soft);
  color: var(--brand);
  display: grid;
  place-items: center;
  margin-bottom: 10px;
}

.empty-title {
  font-weight: 650;
  color: var(--ink);
}

.empty-sub {
  font-size: 12.5px;
  color: var(--ink-3);
  max-width: 360px;
  margin-top: 4px;
}

.track-strip {
  margin-top: 20px;
  padding-top: 16px;
  border-top: 1px solid var(--hairline);
}

.track-head {
  display: flex;
  justify-content: space-between;
  align-items: center;
  font-size: 12px;
  font-weight: 650;
  color: var(--ink-2);
  margin-bottom: 10px;
}

.track-caption {
  font-weight: 500;
  color: var(--ink-3);
}

.track-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 10px;
}

.track-cell {
  padding: 10px 12px;
  border-radius: 9px;
  background: var(--bg-subtle);
  border: 1px solid var(--hairline);
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.track-date {
  font-size: 11px;
  color: var(--ink-3);
}

.track-vals {
  font-size: 12.5px;
  font-weight: 600;
  color: var(--ink);
}

.track-acc {
  font-style: normal;
  color: var(--brand);
  margin-left: 6px;
  font-size: 11.5px;
}

.track-muted {
  font-size: 12px;
  color: var(--ink-4);
}

.cmd-hint {
  display: inline-flex;
  align-items: center;
  gap: 3px;
  padding: 3px 7px;
  border-radius: 6px;
  border: 1px solid var(--hairline);
  background: var(--bg-subtle);
  color: var(--ink-3);
  font-family: var(--font-mono);
  font-size: 10.5px;
  cursor: pointer;
}

.cmd-hint:hover {
  border-color: var(--brand-border);
  color: var(--brand);
}

/* Quick Navigation Rows */
.nav-cards {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.nav-row {
  width: 100%;
  border: 1px solid transparent;
  background: transparent;
  padding: 10px 11px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  gap: 12px;
  cursor: pointer;
  text-align: left;
  transition: all 0.16s ease;
}

.nav-row:hover {
  background: var(--bg-subtle);
  border-color: var(--hairline);
  transform: translateX(2px);
}

.nav-row-icon {
  width: 34px;
  height: 34px;
  border-radius: 9px;
  background: var(--bg-subtle);
  border: 1px solid var(--hairline);
  color: var(--ink-2);
  display: grid;
  place-items: center;
  flex-shrink: 0;
  transition: all 0.16s ease;
}

.nav-row:hover .nav-row-icon {
  background: var(--brand-soft);
  border-color: var(--brand-border);
  color: var(--brand);
}

.nav-row-body {
  flex: 1;
  min-width: 0;
}

.nav-row-body strong {
  display: block;
  font-size: 13px;
  font-weight: 600;
  color: var(--ink);
}

.nav-row-body span {
  display: block;
  font-size: 11.5px;
  color: var(--ink-3);
}

.nav-row-arrow {
  color: var(--ink-4);
  transition: transform 0.16s ease, color 0.16s ease;
}

.nav-row:hover .nav-row-arrow {
  color: var(--brand);
  transform: translateX(2px);
}

/* Forecast Runs */
.empty-runs {
  font-size: 12.5px;
  color: var(--ink-3);
  line-height: 1.55;
  padding: 10px 0 4px;
}

.run-list {
  display: flex;
  flex-direction: column;
}

.run-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 12px;
  padding: 11px 0;
  border-bottom: 1px solid var(--hairline);
}

.run-row:last-child {
  border-bottom: 0;
  padding-bottom: 0;
}

.run-title {
  font-size: 13px;
  font-weight: 600;
  color: var(--ink);
  display: flex;
  align-items: center;
  gap: 8px;
}

.fit-pill {
  font-size: 10.5px;
  font-weight: 600;
  padding: 1px 7px;
  border-radius: 999px;
  background: var(--brand-soft);
  border: 1px solid var(--brand-border);
  color: var(--brand);
}

.run-meta {
  font-size: 11.5px;
  color: var(--ink-3);
  margin-top: 2px;
}

@media (max-width: 1040px) {
  .dash-stage {
    grid-template-columns: 1fr;
  }
  .track-grid {
    grid-template-columns: 1fr;
  }
}
</style>
