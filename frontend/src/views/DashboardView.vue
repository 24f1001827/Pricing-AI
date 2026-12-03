<template>
  <AppShell
    section="Overview"
    :title="`Good ${timeOfDay}, ${firstName}`"
    subtitle="Real-time sales pulse, inventory watch, and demand forecast activity across your catalog."
  >
    <template #actions>
      <n-button
        v-if="latestCompletedJob"
        @click="router.push({ name: 'predictions', params: { uniqueId: latestCompletedJob.unique_id } })"
      >
        Open Price Insights
      </n-button>
      <n-button
        v-if="authStore.canManage"
        type="primary"
        :loading="isTraining"
        @click="startTraining"
      >
        <template #icon><n-icon><SparklesOutline /></n-icon></template>
        Update Price Forecast
      </n-button>
    </template>

    <div v-if="error" class="pi-banner danger">
      <span>{{ error }}</span>
      <n-button text size="tiny" @click="error = null">Dismiss</n-button>
    </div>

    <div v-if="retrainSuggestion?.should_retrain" class="pi-banner warn">
      <div>
        <strong>Forecast refresh recommended</strong> — New sales patterns detected ({{ retrainSuggestion.triggers.join(', ') }}).
      </div>
      <n-button v-if="authStore.canManage" size="small" type="warning" @click="startTraining">Refresh Now</n-button>
    </div>

    <div v-if="inventoryAlertCount > 0" class="pi-banner info">
      <div>
        <strong>{{ inventoryAlertCount }} product(s) running low</strong> — Below reorder point or approaching stockout.
      </div>
      <n-button size="small" @click="router.push('/inventory')">Review Stock</n-button>
    </div>

    <!-- Stripe-Style KPI Strip -->
    <KpiStrip :items="kpiItems" />

    <!-- Main 2-Column Stage -->
    <div class="dash-stage">
      <!-- Left: Interactive Revenue Pulse -->
      <section class="pi-surface-pad">
        <div class="pi-section-head">
          <div>
            <h2 class="pi-section-title">Revenue Pulse</h2>
            <p class="pi-section-sub">Historical sales performance across recorded orders</p>
          </div>
          <n-radio-group v-model:value="granularity" size="small" @update:value="loadTrend">
            <n-radio-button value="daily">Daily</n-radio-button>
            <n-radio-button value="weekly">Weekly</n-radio-button>
            <n-radio-button value="monthly">Monthly</n-radio-button>
          </n-radio-group>
        </div>

        <div v-if="!trendRows.length" class="empty-chart">
          <p class="empty-title">No sales recorded yet</p>
          <p class="empty-sub">Import a CSV or log your first order to unlock revenue trends and price recommendations.</p>
          <n-button size="small" type="primary" style="margin-top: 12px" @click="router.push('/orders')">
            Import Sales Data
          </n-button>
        </div>
        <div v-else class="chart-box">
          <canvas ref="trendCanvas"></canvas>
        </div>

        <!-- Nightly Forecast Track Record -->
        <div v-if="evaluations.length" class="track-strip">
          <div class="track-head">
            <span>Recent Forecast Track Record</span>
            <span class="track-caption">Nightly predicted vs. actual units</span>
          </div>
          <div class="track-grid">
            <div v-for="ev in evaluations.slice(0, 3)" :key="ev.id" class="track-cell">
              <span class="pi-mono track-date">{{ ev.date }}</span>
              <span v-if="ev.skipped" class="track-muted">Closed day</span>
              <span v-else class="pi-tabular track-vals">
                {{ ev.predicted_units?.toFixed(0) }} est. / {{ ev.actual_units }} sold
                <em v-if="ev.error != null" class="track-acc">{{ Math.round((1 - Math.min(ev.error, 1)) * 100) }}%</em>
              </span>
            </div>
          </div>
        </div>
      </section>

      <!-- Right: Workspace Shortcuts & Forecast Runs -->
      <div class="dash-side">
        <section class="pi-surface-pad">
          <h2 class="pi-section-title" style="margin-bottom: 12px">Quick Navigation</h2>
          <div class="nav-cards">
            <button class="nav-row" @click="router.push('/products')">
              <div class="nav-row-icon"><n-icon><CubeOutline /></n-icon></div>
              <div class="nav-row-body">
                <strong>Product Catalog</strong>
                <span>Prices, min/max limits &amp; lead times</span>
              </div>
              <n-icon class="nav-row-arrow"><ArrowForwardOutline /></n-icon>
            </button>

            <button class="nav-row" @click="router.push('/inventory')">
              <div class="nav-row-icon"><n-icon><LayersOutline /></n-icon></div>
              <div class="nav-row-body">
                <strong>Inventory Health</strong>
                <span>Days of stock left &amp; restock quantities</span>
              </div>
              <n-icon class="nav-row-arrow"><ArrowForwardOutline /></n-icon>
            </button>

            <button class="nav-row" @click="router.push('/ab-tests')">
              <div class="nav-row-icon"><n-icon><FlaskOutline /></n-icon></div>
              <div class="nav-row-body">
                <strong>Price Experiments</strong>
                <span>Compare Option A vs. Option B lift</span>
              </div>
              <n-icon class="nav-row-arrow"><ArrowForwardOutline /></n-icon>
            </button>

            <button class="nav-row" @click="router.push('/reports')">
              <div class="nav-row-icon"><n-icon><DocumentTextOutline /></n-icon></div>
              <div class="nav-row-body">
                <strong>Executive Reports</strong>
                <span>Preview summaries &amp; export PDFs</span>
              </div>
              <n-icon class="nav-row-arrow"><ArrowForwardOutline /></n-icon>
            </button>
          </div>
        </section>

        <section class="pi-surface-pad">
          <div class="pi-section-head" style="margin-bottom: 10px">
            <h2 class="pi-section-title">Forecast Runs</h2>
            <n-tag v-if="latestJob" :type="statusType(latestJob.status)" size="small">
              {{ statusLabel(latestJob.status) }}
            </n-tag>
          </div>

          <div v-if="!trainingJobs.length" class="empty-runs">
            No forecasts generated yet. Add at least 20 order items, then click <strong>Update Price Forecast</strong>.
          </div>

          <div v-else class="run-list">
            <div v-for="(job, idx) in trainingJobs.slice(0, 4)" :key="job.unique_id" class="run-row">
              <div>
                <p class="run-title">
                  Forecast #{{ trainingJobs.length - idx }}
                  <span v-if="job.metrics?.r2 != null" class="fit-pill pi-mono">
                    {{ Math.round(job.metrics.r2 * 100) }}% fit
                  </span>
                </p>
                <p class="run-meta">{{ formatDate(job.created_at) }} · {{ formatTrigger(job.trigger) }}</p>
              </div>
              <div class="run-actions">
                <n-button
                  v-if="job.status === 'completed'"
                  size="tiny"
                  type="primary"
                  ghost
                  @click="router.push({ name: 'predictions', params: { uniqueId: job.unique_id } })"
                >
                  Open
                </n-button>
                <n-button
                  v-else-if="job.status === 'training' || job.status === 'pending'"
                  size="tiny"
                  @click="router.push({ name: 'training', params: { uniqueId: job.unique_id } })"
                >
                  Status
                </n-button>
                <n-tag v-else type="error" size="tiny">Failed</n-tag>
              </div>
            </div>
          </div>
        </section>
      </div>
    </div>
  </AppShell>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, computed, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useOrdersStore } from '@/stores/orders'
import { useProductsStore } from '@/stores/products'
import { useTrainingStore } from '@/stores/training'
import { NButton, NIcon, NRadioButton, NRadioGroup, NTag } from 'naive-ui'
import {
  ArrowForwardOutline,
  CubeOutline,
  DocumentTextOutline,
  FlaskOutline,
  LayersOutline,
  SparklesOutline,
} from '@vicons/ionicons5'
import AppShell from '@/components/AppShell.vue'
import KpiStrip from '@/components/KpiStrip.vue'
import api from '@/services/api'

const router = useRouter()
const authStore = useAuthStore()
const ordersStore = useOrdersStore()
const productsStore = useProductsStore()
const trainingStore = useTrainingStore()

const summary = ref(null)
const trainingJobs = ref([])
const evaluations = ref([])
const inventoryItems = ref([])
const retrainSuggestion = ref(null)
const trendRows = ref([])
const granularity = ref('daily')
const isTraining = ref(false)
const error = ref(null)
const trendCanvas = ref(null)
let chartInstance = null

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
      sub: range,
    },
    {
      label: 'Total Orders',
      value: Number(orders).toLocaleString('en-US'),
      sub: orders > 0 ? `Avg. $${(rev / orders).toFixed(2)} / order` : 'Awaiting first order',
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
      label: 'Unique Customers',
      value: Number(summary.value?.unique_customers ?? 0).toLocaleString('en-US'),
      sub: 'Recorded buyers',
    })
  }

  base.push({
    label: 'Active Catalog',
    value: `${prods} SKUs`,
    badge: inventoryAlertCount.value > 0 ? `${inventoryAlertCount.value} low` : 'Healthy',
    tone: inventoryAlertCount.value > 0 ? 'warn' : 'pos',
    sub: latestCompletedJob.value ? 'Price forecast active' : 'No forecast yet',
  })

  return base
})

function statusType(status) {
  return { completed: 'success', training: 'warning', failed: 'error', pending: 'default' }[status] || 'default'
}

function statusLabel(status) {
  return { completed: 'Active', training: 'Running', failed: 'Failed', pending: 'Queued' }[status] || status
}

function formatTrigger(trigger) {
  if (!trigger || trigger === 'manual') return 'Manual run'
  return 'Auto refresh'
}

function formatDate(dt) {
  return new Date(dt).toLocaleDateString('en-US', { month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit' })
}

async function loadTrend() {
  try {
    const res = await api.get(`/orders/aggregated?granularity=${granularity.value}`)
    trendRows.value = res.data || []
    await nextTick()
    renderTrendChart()
  } catch {
    trendRows.value = []
  }
}

function renderTrendChart() {
  if (!trendCanvas.value || !trendRows.value.length) return
  import('chart.js').then(({ Chart, registerables }) => {
    Chart.register(...registerables)
    const existing = Chart.getChart(trendCanvas.value)
    if (existing) existing.destroy()

    const ctx = trendCanvas.value.getContext('2d')
    const grad = ctx.createLinearGradient(0, 0, 0, 260)
    grad.addColorStop(0, 'rgba(13, 110, 82, 0.18)')
    grad.addColorStop(1, 'rgba(13, 110, 82, 0.0)')

    const datasets = [
      {
        label: 'Revenue ($)',
        data: trendRows.value.map((r) => r.revenue),
        borderColor: '#0d6e52',
        backgroundColor: grad,
        fill: true,
        borderWidth: 2,
        pointRadius: 0,
        pointHoverRadius: 4,
        tension: 0.35,
      },
    ]

    if (!authStore.isEmployee && trendRows.value.some((r) => r.profit != null)) {
      datasets.push({
        label: 'Profit ($)',
        data: trendRows.value.map((r) => r.profit),
        borderColor: '#68736e',
        borderDash: [4, 4],
        fill: false,
        borderWidth: 1.5,
        pointRadius: 0,
        tension: 0.35,
      })
    }

    chartInstance = new Chart(trendCanvas.value, {
      type: 'line',
      data: {
        labels: trendRows.value.map((r) => r.period),
        datasets,
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        interaction: { mode: 'index', intersect: false },
        plugins: {
          legend: {
            display: datasets.length > 1,
            position: 'top',
            align: 'end',
            labels: { boxWidth: 10, usePointStyle: true, font: { size: 11 } },
          },
        },
        scales: {
          x: {
            grid: { display: false },
            ticks: { maxTicksLimit: 8, color: '#68736e', font: { size: 11 } },
          },
          y: {
            beginAtZero: true,
            border: { display: false },
            grid: { color: 'rgba(12, 17, 15, 0.05)' },
            ticks: {
              color: '#68736e',
              font: { size: 11 },
              callback: (v) => `$${Number(v).toLocaleString()}`,
            },
          },
        },
      },
    })
  })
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

onBeforeUnmount(() => {
  if (chartInstance) {
    chartInstance.destroy()
    chartInstance = null
  }
})

async function startTraining() {
  isTraining.value = true
  error.value = null
  try {
    const job = await trainingStore.startTraining()
    router.push({ name: 'training', params: { uniqueId: job.unique_id } })
  } catch (err) {
    error.value = err.response?.data?.detail || 'Failed to start forecast run'
    isTraining.value = false
  }
}
</script>

<style scoped>
.dash-stage {
  display: grid;
  grid-template-columns: minmax(0, 1.55fr) minmax(320px, 1fr);
  gap: 20px;
  align-items: start;
}

.dash-side {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.chart-box {
  height: 270px;
}

.empty-chart {
  height: 240px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  text-align: center;
  background: var(--bg-canvas);
  border: 1px dashed var(--hairline-strong);
  border-radius: var(--radius-sm);
  padding: 24px;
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
  font-size: 11.5px;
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
  padding: 9px 11px;
  border-radius: 7px;
  background: var(--bg-canvas);
  border: 1px solid var(--hairline);
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.track-date {
  font-size: 11px;
  color: var(--ink-3);
}

.track-vals {
  font-size: 12px;
  font-weight: 600;
  color: var(--ink);
}

.track-acc {
  font-style: normal;
  color: var(--brand);
  margin-left: 4px;
}

.track-muted {
  font-size: 12px;
  color: var(--ink-4);
}

/* Quick Navigation Rows */
.nav-cards {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.nav-row {
  width: 100%;
  border: 1px solid transparent;
  background: transparent;
  padding: 10px 10px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  gap: 12px;
  cursor: pointer;
  text-align: left;
  transition: background 0.14s, border-color 0.14s;
}

.nav-row:hover {
  background: var(--bg-canvas);
  border-color: var(--hairline);
}

.nav-row-icon {
  width: 32px;
  height: 32px;
  border-radius: 7px;
  background: var(--bg-subtle);
  color: var(--ink-2);
  display: grid;
  place-items: center;
  font-size: 16px;
  flex-shrink: 0;
}

.nav-row:hover .nav-row-icon {
  background: var(--brand-soft);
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
  font-size: 12px;
  color: var(--ink-3);
}

.nav-row-arrow {
  color: var(--ink-4);
  font-size: 14px;
}

/* Forecast Runs */
.empty-runs {
  font-size: 12.5px;
  color: var(--ink-3);
  line-height: 1.5;
  padding: 12px 0 4px;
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
  padding: 10px 0;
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
  padding: 1px 6px;
  border-radius: 5px;
  background: var(--brand-soft);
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
