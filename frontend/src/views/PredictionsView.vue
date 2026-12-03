<template>
  <AppShell
    section="Price Insights"
    title="Price Insights &amp; Advisor"
    subtitle="Recommended prices, demand outlook, and interactive revenue trade-offs across your catalog."
  >
    <template #actions>
      <span v-if="predictions" class="goal-pill">
        Goal: Maximize {{ goalLabel }}
      </span>
    </template>

    <div v-if="loading" class="loading-box pi-surface">
      <n-spin size="medium" />
      <span>Loading price recommendations…</span>
    </div>

    <div v-else-if="error" class="pi-banner danger">
      <span>{{ error }}</span>
      <n-button text size="tiny" @click="error = null">Dismiss</n-button>
    </div>

    <template v-else-if="predictions">
      <div v-if="notice" class="pi-banner info">
        <span>{{ notice }}</span>
        <n-button text size="tiny" @click="notice = null">Dismiss</n-button>
      </div>

      <KpiStrip :items="kpiItems" />

      <div class="insights-stage">
        <!-- Left Column: Curve, Recommendations, Forecast -->
        <div class="insights-main">
          <!-- Interactive Price vs Revenue Curve -->
          <section class="pi-surface-pad">
            <div class="pi-section-head">
              <div>
                <h2 class="pi-section-title">Revenue &amp; Demand by Price</h2>
                <p class="pi-section-sub">
                  {{ selectedProduct === 'all' ? 'Combined catalog outlook across tested price points' : `Price sensitivity for ${selectedProductName}` }}
                </p>
              </div>
              <n-select
                v-if="predictions.product_results?.length"
                v-model:value="selectedProduct"
                :options="productOptions"
                size="small"
                style="width: 230px"
              />
            </div>
            <div class="curve-wrap">
              <canvas ref="chartCanvas"></canvas>
            </div>
          </section>

          <!-- Per-Product Recommendations -->
          <section class="pi-surface">
            <div class="table-head">
              <div>
                <h2 class="pi-section-title">Recommended Prices by Product</h2>
                <p class="pi-section-sub">Within your configured minimum and maximum price limits</p>
              </div>
            </div>
            <n-data-table
              :columns="productColumns"
              :data="predictions.product_results || []"
              :bordered="false"
              :striped="true"
            />
          </section>

          <!-- Demand Outlook -->
          <section class="pi-surface-pad">
            <div class="pi-section-head">
              <div>
                <h2 class="pi-section-title">Sales Volume Outlook</h2>
                <p class="pi-section-sub">Estimated unit sales accounting for upcoming calendar events</p>
              </div>
              <n-radio-group v-model:value="forecastPeriod" size="small">
                <n-radio-button value="day1">Tomorrow</n-radio-button>
                <n-radio-button value="day7">Next 7 Days</n-radio-button>
                <n-radio-button value="day30">Next 30 Days</n-radio-button>
              </n-radio-group>
            </div>

            <div class="outlook-grid">
              <div
                v-for="product in predictions.product_results"
                :key="product.product"
                class="outlook-cell"
              >
                <span class="outlook-name">{{ product.product_name || product.product }}</span>
                <strong class="outlook-val pi-tabular">{{ product.forecast?.[forecastPeriod]?.toFixed(0) || '—' }} units</strong>
                <span class="outlook-sub">{{ forecastLabel }}</span>
              </div>
              <div v-if="predictions.demand_forecast?.total" class="outlook-cell highlight">
                <span class="outlook-name">Catalog Total</span>
                <strong class="outlook-val pi-tabular">{{ predictions.demand_forecast.total?.[forecastPeriod]?.toFixed(0) || '—' }} units</strong>
                <span class="outlook-sub">{{ forecastLabel }}</span>
              </div>
            </div>
          </section>

          <!-- Price Point Comparison -->
          <section class="pi-surface">
            <div class="table-head">
              <div>
                <h2 class="pi-section-title">Price Point Comparison</h2>
                <p class="pi-section-sub">Sampled price points showing volume and revenue trade-offs</p>
              </div>
            </div>
            <n-data-table
              :columns="curveColumns"
              :data="samplePoints"
              :bordered="false"
              :striped="true"
              size="small"
            />
          </section>
        </div>

        <!-- Right Sticky Column: AI Business Advisor -->
        <aside class="advisor-dock pi-surface">
          <div class="advisor-head">
            <div class="advisor-title-row">
              <span class="advisor-dot"></span>
              <strong>AI Business Advisor</strong>
            </div>
            <p>Ask plain-English questions about sales, inventory, or price changes.</p>
          </div>

          <div class="advisor-messages" ref="chatContainer">
            <div v-if="chatHistory.length === 0" class="advisor-empty">
              <p class="advisor-empty-title">Try asking:</p>
              <div class="suggestion-list">
                <button
                  v-for="s in suggestions"
                  :key="s"
                  class="suggestion-pill"
                  @click="sendSuggestion(s)"
                >
                  {{ s }}
                </button>
              </div>
            </div>

            <div v-for="(msg, i) in chatHistory" :key="i" class="chat-row" :class="msg.role">
              <div class="chat-bubble">
                <div class="chat-text">{{ msg.content }}</div>

                <div v-if="msg.charts && msg.charts.length" class="chat-charts">
                  <div v-for="(chart, ci) in msg.charts" :key="ci" class="chat-chart-box">
                    <p class="chat-chart-title">{{ chart.title }}</p>
                    <canvas :ref="(el) => renderInlineChart(el, chart, `${i}-${ci}`)" height="150"></canvas>
                  </div>
                </div>

                <div v-if="msg.proposals && msg.proposals.length" class="chat-proposals">
                  <div v-for="prop in msg.proposals" :key="prop.proposal_id" class="proposal-card">
                    <span class="proposal-summary">{{ prop.summary }}</span>
                    <n-button
                      v-if="!prop.confirmed && authStore.canManage"
                      size="tiny"
                      type="primary"
                      :loading="prop.confirming"
                      @click="confirmProposal(prop)"
                    >
                      Approve
                    </n-button>
                    <n-tag v-else-if="prop.confirmed" type="success" size="tiny">Approved</n-tag>
                  </div>
                </div>
              </div>
            </div>

            <div v-if="chatLoading" class="chat-row assistant">
              <div class="chat-bubble typing">
                <span></span><span></span><span></span>
              </div>
            </div>
          </div>

          <div v-if="chatHistory.length > 0" class="quick-chips">
            <button
              v-for="s in suggestions.slice(0, 2)"
              :key="s"
              class="mini-chip"
              @click="sendSuggestion(s)"
            >
              {{ s }}
            </button>
          </div>

          <div class="advisor-input">
            <n-input
              v-model:value="chatMessage"
              placeholder="Ask a question…"
              :disabled="chatLoading"
              @keyup.enter="sendMessage"
            />
            <n-button type="primary" :disabled="chatLoading || !chatMessage.trim()" @click="sendMessage">
              Ask
            </n-button>
          </div>
        </aside>
      </div>
    </template>
  </AppShell>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, computed, nextTick, watch, h } from 'vue'
import { useRoute } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { usePredictionsStore } from '@/stores/predictions'
import { useProductsStore } from '@/stores/products'
import {
  NButton,
  NDataTable,
  NInput,
  NRadioButton,
  NRadioGroup,
  NSelect,
  NSpin,
  NTag,
} from 'naive-ui'
import AppShell from '@/components/AppShell.vue'
import KpiStrip from '@/components/KpiStrip.vue'
import api from '@/services/api'

const route = useRoute()
const authStore = useAuthStore()
const predictionsStore = usePredictionsStore()
const productsStore = useProductsStore()

const uniqueId = route.params.uniqueId
const loading = ref(true)
const error = ref(null)
const notice = ref(null)
const predictions = ref(null)
const chartCanvas = ref(null)
let chartInstance = null
const selectedProduct = ref('all')
const forecastPeriod = ref('day1')
const chatHistory = ref([])
const chatMessage = ref('')
const chatLoading = ref(false)
const chatContainer = ref(null)

const forecastLabel = computed(() => ({
  day1: 'Tomorrow',
  day7: 'Next 7 days',
  day30: 'Next 30 days',
}[forecastPeriod.value]))

const goalLabel = computed(() => {
  const obj = predictions.value?.optimization_objective || 'revenue'
  return { revenue: 'Revenue', profit: 'Profit', units: 'Units Sold' }[obj] || obj
})

const selectedProductName = computed(() => {
  const found = predictions.value?.product_results?.find((p) => p.product === selectedProduct.value)
  return found?.product_name || selectedProduct.value
})

const kpiItems = computed(() => {
  const p = predictions.value
  if (!p) return []
  const r2 = p.model_summary?.metrics?.r2
  const fitBadge = r2 != null ? `${Math.round(r2 * 100)}% fit` : null
  return [
    {
      label: p.product_results?.length > 1 ? 'Recommended Avg. Price' : 'Recommended Price',
      value: `$${p.optimal_price}`,
      badge: 'Optimal',
      tone: 'pos',
      sub: `Goal: Maximize ${goalLabel.value}`,
    },
    {
      label: 'Expected Daily Volume',
      value: `${p.predicted_demand} units`,
      sub: 'Across analyzed catalog',
    },
    {
      label: 'Projected Daily Revenue',
      value: `$${Number(p.expected_revenue || 0).toLocaleString('en-US', { maximumFractionDigits: 0 })}`,
      sub: 'At recommended prices',
    },
    {
      label: 'Catalog Coverage',
      value: `${p.product_results?.length || 0} SKUs`,
      badge: fitBadge,
      tone: 'neutral',
      sub: p.model_summary?.metrics?.mae != null ? `±${p.model_summary.metrics.mae} units/day typical variance` : 'Forecast ready',
    },
  ]
})

const productOptions = computed(() => {
  const opts = [{ label: 'All Products (Combined)', value: 'all' }]
  predictions.value?.product_results?.forEach((p) =>
    opts.push({ label: p.product_name || p.product, value: p.product })
  )
  return opts
})

const samplePoints = computed(() => {
  const curve = selectedProduct.value === 'all'
    ? predictions.value?.price_demand_curve
    : predictions.value?.product_results?.find((p) => p.product === selectedProduct.value)?.curve
  if (!curve) return []
  const step = Math.max(1, Math.floor(curve.length / 10))
  return curve.filter((_, i) => i % step === 0)
})

const productColumns = computed(() => {
  const cols = [
    {
      title: 'Product',
      key: 'product',
      render: (r) => h('div', { style: 'display:flex;flex-direction:column;gap:2px' }, [
        h('strong', { style: 'font-weight:600;color:var(--ink)' }, r.product_name || r.product),
        h('span', { class: 'pi-sku-pill', style: 'width:fit-content' }, r.product),
      ]),
    },
    {
      title: 'Recommended Price',
      key: 'optimal_price',
      render: (r) => h('strong', { class: 'pi-mono' }, `$${r.optimal_price}`),
    },
    {
      title: 'Stock-Adjusted Price',
      key: 'inventory_adjusted_price',
      render: (r) => h('span', { class: 'pi-mono' }, r.inventory_adjusted_price != null ? `$${r.inventory_adjusted_price}` : '—'),
    },
    {
      title: 'Daily Demand',
      key: 'predicted_demand',
      render: (r) => h('span', { class: 'pi-tabular' }, `${r.predicted_demand} units`),
    },
    {
      title: 'Daily Revenue',
      key: 'expected_revenue',
      render: (r) => h('span', { class: 'pi-mono' }, `$${r.expected_revenue?.toFixed(2)}`),
    },
  ]

  if (!authStore.isEmployee) {
    cols.push({
      title: 'Daily Profit',
      key: 'expected_profit',
      render: (r) => h('span', { class: 'pi-mono' }, r.expected_profit != null ? `$${r.expected_profit?.toFixed(2)}` : '—'),
    })
  }

  if (authStore.canManage) {
    cols.push({
      title: '',
      key: 'apply',
      align: 'right',
      render: (r) => h(
        NButton,
        {
          size: 'tiny',
          type: 'primary',
          ghost: true,
          onClick: () => applyPrice(r.product, r.inventory_adjusted_price ?? r.optimal_price),
        },
        { default: () => 'Apply Price' }
      ),
    })
  }

  return cols
})

const curveColumns = computed(() => {
  const cols = [
    { title: 'Price Point', key: 'price', render: (r) => h('span', { class: 'pi-mono' }, `$${r.price}`) },
    { title: 'Est. Units / Day', key: 'predicted_demand', render: (r) => `${r.predicted_demand} units` },
    { title: 'Est. Revenue / Day', key: 'revenue', render: (r) => h('span', { class: 'pi-mono' }, `$${r.revenue}`) },
  ]
  if (!authStore.isEmployee) {
    cols.push({
      title: 'Est. Profit / Day',
      key: 'profit',
      render: (r) => h('span', { class: 'pi-mono' }, r.profit != null ? `$${r.profit}` : '—'),
    })
  }
  return cols
})

const suggestions = computed(() => (
  authStore.isEmployee
    ? [
        'Which products need restocking soon?',
        'What is our total revenue and top products?',
        'Were there any unusual sales spikes?',
        'How accurate have recent forecasts been?',
      ]
    : [
        'Why is this price recommended?',
        'Which products need restocking soon?',
        'What is my total revenue and top products?',
        'How accurate have recent forecasts been?',
      ]
))

const inlineCharts = new Map()

function renderInlineChart(canvasEl, spec, key) {
  if (!canvasEl || inlineCharts.has(key)) return
  import('chart.js').then(({ Chart, registerables }) => {
    Chart.register(...registerables)
    const existing = Chart.getChart(canvasEl)
    if (existing) existing.destroy()
    const instance = new Chart(canvasEl, {
      type: spec.chart_type || 'bar',
      data: {
        labels: spec.labels || [],
        datasets: (spec.datasets || []).map((ds, idx) => ({
          label: ds.label || `Series ${idx + 1}`,
          data: ds.data || [],
          backgroundColor: idx === 0 ? 'rgba(13, 110, 82, 0.72)' : 'rgba(59, 68, 64, 0.55)',
          borderColor: idx === 0 ? '#0d6e52' : '#3b4440',
          borderWidth: 1.5,
          borderRadius: 4,
          tension: 0.35,
        })),
      },
      options: { responsive: true, maintainAspectRatio: false },
    })
    inlineCharts.set(key, instance)
  })
}

async function confirmProposal(prop) {
  prop.confirming = true
  try {
    const res = await api.post('/predictions/chat/confirm-action', {
      action_type: prop.action_type,
      params: prop.params,
    })
    prop.confirmed = true
    notice.value = res.data.message || 'Action applied.'
  } catch (err) {
    error.value = err.response?.data?.detail || 'Failed to apply proposed action'
  } finally {
    prop.confirming = false
  }
}

async function applyPrice(productId, price) {
  try {
    await productsStore.applyRecommendedPrice(productId, price)
    notice.value = `Updated ${productId} base price to $${price}.`
  } catch (err) {
    error.value = err.response?.data?.detail || 'Could not apply price'
  }
}

onMounted(async () => {
  try {
    predictions.value = await predictionsStore.getPredictions(uniqueId)
    await nextTick()
    drawChart()
  } catch {
    error.value = 'Failed to load price recommendations'
  } finally {
    loading.value = false
  }
})

onBeforeUnmount(() => {
  if (chartInstance) {
    chartInstance.destroy()
    chartInstance = null
  }
})

watch(selectedProduct, () => {
  nextTick(() => drawChart())
})

function drawChart() {
  if (!chartCanvas.value || !predictions.value) return
  const curve = selectedProduct.value === 'all'
    ? predictions.value.price_demand_curve
    : predictions.value.product_results?.find((p) => p.product === selectedProduct.value)?.curve
  if (!curve) return

  import('chart.js').then(({ Chart, registerables }) => {
    Chart.register(...registerables)
    const existing = Chart.getChart(chartCanvas.value)
    if (existing) existing.destroy()

    const ctx = chartCanvas.value.getContext('2d')
    const grad = ctx.createLinearGradient(0, 0, 0, 280)
    grad.addColorStop(0, 'rgba(13, 110, 82, 0.16)')
    grad.addColorStop(1, 'rgba(13, 110, 82, 0.0)')

    chartInstance = new Chart(chartCanvas.value, {
      type: 'line',
      data: {
        labels: curve.map((p) => `$${p.price}`),
        datasets: [
          {
            label: 'Revenue ($)',
            data: curve.map((p) => p.revenue),
            borderColor: '#0d6e52',
            backgroundColor: grad,
            fill: true,
            borderWidth: 2.2,
            pointRadius: 0,
            pointHoverRadius: 4,
            tension: 0.35,
            yAxisID: 'y',
          },
          {
            label: 'Units Sold',
            data: curve.map((p) => p.predicted_demand),
            borderColor: '#68736e',
            borderDash: [4, 4],
            borderWidth: 1.6,
            pointRadius: 0,
            tension: 0.35,
            yAxisID: 'y1',
          },
        ],
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        interaction: { mode: 'index', intersect: false },
        plugins: {
          legend: {
            position: 'top',
            align: 'end',
            labels: { boxWidth: 10, usePointStyle: true, font: { size: 11 } },
          },
        },
        scales: {
          x: {
            grid: { display: false },
            ticks: { maxTicksLimit: 10, color: '#68736e', font: { size: 11 } },
          },
          y: {
            type: 'linear',
            position: 'left',
            border: { display: false },
            grid: { color: 'rgba(12, 17, 15, 0.05)' },
            ticks: { color: '#68736e', font: { size: 11 }, callback: (v) => `$${v}` },
          },
          y1: {
            type: 'linear',
            position: 'right',
            border: { display: false },
            grid: { drawOnChartArea: false },
            ticks: { color: '#96a19c', font: { size: 11 }, callback: (v) => `${v} u` },
          },
        },
      },
    })
  })
}

async function sendMessage() {
  if (!chatMessage.value.trim() || chatLoading.value) return
  const msg = chatMessage.value.trim()
  chatHistory.value.push({ role: 'user', content: msg })
  chatMessage.value = ''
  chatLoading.value = true
  try {
    const res = await api.post(`/predictions/chat/${uniqueId}`, {
      message: msg,
      history: chatHistory.value.slice(0, -1).map((m) => ({ role: m.role, content: m.content })),
    })
    chatHistory.value.push({
      role: 'assistant',
      content: res.data.response,
      proposals: (res.data.proposals || []).map((p) => ({ ...p, confirmed: false, confirming: false })),
      charts: res.data.charts || [],
    })
  } catch {
    chatHistory.value.push({ role: 'assistant', content: 'Sorry, I could not process that request. Please try again.' })
  } finally {
    chatLoading.value = false
    await nextTick()
    if (chatContainer.value) chatContainer.value.scrollTop = chatContainer.value.scrollHeight
  }
}

function sendSuggestion(s) {
  chatMessage.value = s
  sendMessage()
}
</script>

<style scoped>
.goal-pill {
  height: 30px;
  padding: 0 11px;
  border-radius: 7px;
  background: var(--brand-soft);
  border: 1px solid var(--brand-border);
  color: var(--brand);
  font-size: 12px;
  font-weight: 600;
  display: inline-flex;
  align-items: center;
}

.loading-box {
  padding: 64px 24px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  color: var(--ink-3);
}

.insights-stage {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 370px;
  gap: 20px;
  align-items: start;
}

.insights-main {
  display: flex;
  flex-direction: column;
  gap: 20px;
  min-width: 0;
}

.curve-wrap {
  height: 290px;
}

.table-head {
  padding: 18px 20px 14px;
  border-bottom: 1px solid var(--hairline);
}

.outlook-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(155px, 1fr));
  gap: 10px;
}

.outlook-cell {
  padding: 14px 16px;
  border-radius: var(--radius-sm);
  border: 1px solid var(--hairline);
  background: var(--bg-canvas);
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.outlook-cell.highlight {
  background: var(--brand-soft);
  border-color: var(--brand-border);
}

.outlook-name {
  font-size: 11.5px;
  font-weight: 600;
  color: var(--ink-2);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.outlook-val {
  font-family: var(--font-display);
  font-size: 20px;
  font-weight: 700;
  color: var(--ink);
  letter-spacing: -0.02em;
}

.outlook-sub {
  font-size: 11px;
  color: var(--ink-3);
}

/* Sticky AI Advisor Dock */
.advisor-dock {
  position: sticky;
  top: 76px;
  display: flex;
  flex-direction: column;
  height: calc(100vh - 104px);
  max-height: 720px;
  overflow: hidden;
}

.advisor-head {
  padding: 16px 18px 14px;
  border-bottom: 1px solid var(--hairline);
}

.advisor-title-row {
  display: flex;
  align-items: center;
  gap: 8px;
  font-size: 14px;
  margin-bottom: 3px;
}

.advisor-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--brand);
}

.advisor-head p {
  font-size: 12px;
  color: var(--ink-3);
}

.advisor-messages {
  flex: 1;
  overflow-y: auto;
  padding: 14px;
  display: flex;
  flex-direction: column;
  gap: 10px;
  background: var(--bg-canvas);
}

.advisor-empty {
  padding: 12px 4px;
}

.advisor-empty-title {
  font-size: 11.5px;
  font-weight: 600;
  color: var(--ink-3);
  margin-bottom: 10px;
}

.suggestion-list {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.suggestion-pill {
  border: 1px solid var(--hairline);
  background: var(--surface);
  color: var(--ink-2);
  padding: 9px 12px;
  border-radius: 8px;
  font-size: 12.5px;
  text-align: left;
  cursor: pointer;
  transition: border-color 0.14s, color 0.14s;
}

.suggestion-pill:hover {
  border-color: var(--brand-border);
  color: var(--brand);
}

.chat-row {
  display: flex;
}

.chat-row.user {
  justify-content: flex-end;
}

.chat-bubble {
  max-width: 90%;
  padding: 10px 13px;
  border-radius: 10px;
  font-size: 12.5px;
  line-height: 1.5;
}

.chat-row.user .chat-bubble {
  background: var(--ink);
  color: #ffffff;
  border-bottom-right-radius: 3px;
}

.chat-row.assistant .chat-bubble {
  background: var(--surface);
  border: 1px solid var(--hairline);
  color: var(--ink);
  border-bottom-left-radius: 3px;
}

.chat-text {
  white-space: pre-wrap;
}

.typing span {
  display: inline-block;
  width: 5px;
  height: 5px;
  background: var(--ink-3);
  border-radius: 50%;
  margin: 0 2px;
  animation: bounce 1.2s infinite;
}
.typing span:nth-child(2) { animation-delay: 0.2s; }
.typing span:nth-child(3) { animation-delay: 0.4s; }
@keyframes bounce { 0%, 80%, 100% { transform: translateY(0); } 40% { transform: translateY(-5px); } }

.chat-charts {
  margin-top: 10px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.chat-chart-box {
  background: var(--bg-canvas);
  border: 1px solid var(--hairline);
  border-radius: 7px;
  padding: 8px;
  height: 185px;
}

.chat-chart-title {
  margin: 0 0 4px;
  font-size: 11px;
  font-weight: 650;
  color: var(--ink-2);
}

.chat-proposals {
  margin-top: 10px;
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.proposal-card {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  padding: 8px 10px;
  border-radius: 7px;
  border: 1px solid var(--brand-border);
  background: var(--brand-soft);
  font-size: 12px;
}

.proposal-summary {
  font-weight: 600;
  color: var(--ink);
}

.quick-chips {
  padding: 8px 12px 0;
  display: flex;
  gap: 6px;
  flex-wrap: wrap;
  background: var(--surface);
  border-top: 1px solid var(--hairline);
}

.mini-chip {
  border: 1px solid var(--hairline);
  background: var(--bg-canvas);
  color: var(--ink-2);
  font-size: 11px;
  padding: 4px 8px;
  border-radius: 6px;
  cursor: pointer;
}

.mini-chip:hover {
  border-color: var(--brand-border);
  color: var(--brand);
}

.advisor-input {
  padding: 10px 12px 12px;
  background: var(--surface);
  display: flex;
  gap: 8px;
}

@media (max-width: 1120px) {
  .insights-stage {
    grid-template-columns: 1fr;
  }
  .advisor-dock {
    position: static;
    height: 480px;
  }
}
</style>
