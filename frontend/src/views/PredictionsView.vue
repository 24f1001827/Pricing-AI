<template>
  <AppShell
    section="Price Insights"
    title="Price Simulator &amp; Insights"
    subtitle="Test what-if price points live, inspect revenue curves, and apply optimal prices in one click."
  >
    <template #actions>
      <span v-if="predictions" class="goal-pill">
        <Sliders :size="13" />
        Goal: Maximize {{ goalLabel }}
      </span>
    </template>

    <div v-if="loading" class="loading-box pi-surface">
      <n-spin size="medium" />
      <span>Loading price simulator &amp; demand curves…</span>
    </div>

    <div v-else-if="error" class="pi-banner danger">
      <span>{{ error }}</span>
      <n-button text size="tiny" @click="error = null">Dismiss</n-button>
    </div>

    <template v-else-if="predictions">
      <KpiStrip :items="kpiItems" />

      <!-- FLAGSHIP INTERACTIVE LIVE PRICE SIMULATOR -->
      <Motion
        v-if="simProduct && simPoint"
        :initial="{ opacity: 0, y: 12 }"
        :animate="{ opacity: 1, y: 0 }"
        :transition="{ duration: 0.3 }"
      >
        <section class="sim-card pi-surface-pad">
          <div class="sim-top">
            <div>
              <div class="sim-eyebrow">INTERACTIVE WHAT-IF SANDBOX</div>
              <h2 class="pi-section-title">Live Price Simulator</h2>
              <p class="pi-section-sub">
                Drag the price slider within safe catalog limits to preview real-time unit volume and revenue impact.
              </p>
            </div>

            <div class="sim-controls">
              <n-select
                v-if="predictions.product_results?.length > 1"
                v-model:value="simSku"
                :options="skuOnlyOptions"
                size="small"
                style="width: 220px"
              />
              <n-button
                size="small"
                secondary
                @click="snapToOptimal"
              >
                Snap to Recommended (${{ simProduct.optimal_price }})
              </n-button>
              <n-button
                v-if="authStore.canManage"
                size="small"
                type="primary"
                :loading="applyingSim"
                @click="applySimulatedPrice"
              >
                <template #icon><Check :size="14" /></template>
                Apply ${{ simPoint.price }}
              </n-button>
            </div>
          </div>

          <div class="sim-slider-band">
            <div class="sim-price-readout">
              <span class="sim-readout-label">Simulated Price</span>
              <div class="sim-price-big pi-mono">${{ Number(simPoint.price).toFixed(2) }}</div>
              <span
                class="sim-delta-pill pi-mono"
                :class="Math.abs(simPoint.price - simProduct.optimal_price) < 0.01 ? 'is-opt' : 'is-diff'"
              >
                {{
                  Math.abs(simPoint.price - simProduct.optimal_price) < 0.01
                    ? '★ Optimal Sweet Spot'
                    : `${simPoint.price > simProduct.optimal_price ? '+' : ''}$${(simPoint.price - simProduct.optimal_price).toFixed(2)} vs optimal`
                }}
              </span>
            </div>

            <div class="sim-range-col">
              <input
                v-model.number="simIndex"
                type="range"
                class="yukti-slider"
                :min="0"
                :max="Math.max(0, simCurve.length - 1)"
                step="1"
              />
              <div class="sim-scale pi-mono">
                <span>Min ${{ simCurve[0]?.price }}</span>
                <span class="sim-scale-opt">Recommended ${{ simProduct.optimal_price }}</span>
                <span>Max ${{ simCurve[simCurve.length - 1]?.price }}</span>
              </div>
            </div>
          </div>

          <div class="sim-metrics" :class="{ 'three-cols': authStore.isEmployee }">
            <div class="sim-metric-box">
              <span class="sim-m-label">Est. Daily Volume</span>
              <strong class="sim-m-val pi-tabular">{{ simPoint.predicted_demand }} units</strong>
              <span class="sim-m-sub">~{{ Math.round((simPoint.predicted_demand || 0) * 30) }} units / 30 days</span>
            </div>

            <div class="sim-metric-box highlight">
              <span class="sim-m-label">Projected Daily Revenue</span>
              <strong class="sim-m-val pi-mono">${{ Number(simPoint.revenue || 0).toFixed(2) }}</strong>
              <span class="sim-m-sub" :class="revDeltaPct >= 0 ? 'pos-txt' : 'muted-txt'">
                {{ revDeltaPct >= 0 ? `+${revDeltaPct.toFixed(1)}%` : `${revDeltaPct.toFixed(1)}%` }} vs recommended
              </span>
            </div>

            <div v-if="!authStore.isEmployee" class="sim-metric-box">
              <span class="sim-m-label">Projected Daily Profit</span>
              <strong class="sim-m-val pi-mono">
                {{ simPoint.profit != null ? `$${Number(simPoint.profit).toFixed(2)}` : '—' }}
              </strong>
              <span class="sim-m-sub">
                {{ simPoint.profit != null && simPoint.revenue > 0 ? `${Math.round((simPoint.profit / simPoint.revenue) * 100)}% gross margin` : 'Set unit cost in catalog' }}
              </span>
            </div>

            <div class="sim-metric-box">
              <span class="sim-m-label">30-Day Revenue Run-Rate</span>
              <strong class="sim-m-val pi-mono">
                ${{ Math.round((simPoint.revenue || 0) * 30).toLocaleString('en-US') }}
              </strong>
              <span class="sim-m-sub">At simulated price point</span>
            </div>
          </div>
        </section>
      </Motion>

      <div class="insights-stage">
        <!-- Left Column: ECharts Curve, Recommendations, Outlook -->
        <div class="insights-main">
          <!-- Interactive Price vs Revenue ECharts Curve -->
          <section class="pi-surface-pad">
            <div class="pi-section-head">
              <div>
                <h2 class="pi-section-title">Revenue &amp; Demand Response Curve</h2>
                <p class="pi-section-sub">
                  {{ selectedProduct === 'all' ? 'Combined catalog outlook across candidate prices' : `Price sensitivity curve for ${selectedProductName}` }}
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
            <YuktiChart :option="curveChartOption" height="300px" />
          </section>

          <!-- Per-Product Recommendations -->
          <section class="pi-surface">
            <div class="table-head">
              <div>
                <h2 class="pi-section-title">Recommended Prices by Product</h2>
                <p class="pi-section-sub">Constrained safely within your configured minimum and maximum price limits</p>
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
                <p class="pi-section-sub">Projected unit demand factoring in seasonality and upcoming events</p>
              </div>
              <div class="seg-group">
                <button
                  v-for="p in [
                    { key: 'day1', label: 'Tomorrow' },
                    { key: 'day7', label: '7 Days' },
                    { key: 'day30', label: '30 Days' },
                  ]"
                  :key="p.key"
                  class="seg-btn"
                  :class="{ active: forecastPeriod === p.key }"
                  @click="forecastPeriod = p.key"
                >
                  {{ p.label }}
                </button>
              </div>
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
                <p class="pi-section-sub">Sampled candidate prices showing unit volume and daily revenue trade-offs</p>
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

        <!-- Right Sticky Column: Yukti AI Business Advisor -->
        <aside class="advisor-dock pi-surface">
          <div class="advisor-head">
            <div class="advisor-title-row">
              <span class="advisor-dot"></span>
              <strong>Yukti AI Advisor</strong>
            </div>
            <p>Ask plain-English questions about demand, stock cover, or price changes.</p>
          </div>

          <div ref="chatContainer" class="advisor-messages">
            <div v-if="chatHistory.length === 0" class="advisor-empty">
              <p class="advisor-empty-title">Suggested prompts</p>
              <div class="suggestion-list">
                <button
                  v-for="s in suggestions"
                  :key="s"
                  class="suggestion-pill"
                  @click="sendSuggestion(s)"
                >
                  <Sparkles :size="12" class="pill-ico" />
                  <span>{{ s }}</span>
                </button>
              </div>
            </div>

            <div v-for="(msg, i) in chatHistory" :key="i" class="chat-row" :class="msg.role">
              <div class="chat-bubble">
                <div class="chat-text">{{ msg.content }}</div>

                <div v-if="msg.charts && msg.charts.length" class="chat-charts">
                  <div v-for="(chart, ci) in msg.charts" :key="ci" class="chat-chart-box">
                    <p class="chat-chart-title">{{ chart.title }}</p>
                    <YuktiChart :option="buildInlineChartOption(chart)" height="165px" />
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
                    <n-tag v-else-if="prop.confirmed" type="success" size="tiny">Applied</n-tag>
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
              placeholder="Ask Yukti about prices or sales…"
              :disabled="chatLoading"
              @keyup.enter="sendMessage"
            />
            <n-button type="primary" :disabled="chatLoading || !chatMessage.trim()" @click="sendMessage">
              <template #icon><Send :size="14" /></template>
            </n-button>
          </div>
        </aside>
      </div>
    </template>
  </AppShell>
</template>

<script setup>
import { ref, onMounted, computed, nextTick, watch, h } from 'vue'
import { useRoute } from 'vue-router'
import { Motion } from 'motion-v'
import { toast } from 'vue-sonner'
import { Check, Send, Sliders, Sparkles } from 'lucide-vue-next'
import {
  NButton,
  NDataTable,
  NInput,
  NSelect,
  NSpin,
  NTag,
} from 'naive-ui'
import { useAuthStore } from '@/stores/auth'
import { usePredictionsStore } from '@/stores/predictions'
import { useProductsStore } from '@/stores/products'
import AppShell from '@/components/AppShell.vue'
import KpiStrip from '@/components/KpiStrip.vue'
import YuktiChart from '@/components/YuktiChart.vue'
import api from '@/services/api'

const route = useRoute()
const authStore = useAuthStore()
const predictionsStore = usePredictionsStore()
const productsStore = useProductsStore()

const uniqueId = route.params.uniqueId
const loading = ref(true)
const error = ref(null)
const predictions = ref(null)
const selectedProduct = ref('all')
const forecastPeriod = ref('day1')

// Live Simulator state
const simSku = ref(null)
const simIndex = ref(0)
const applyingSim = ref(false)

// Chat Advisor state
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

const skuOnlyOptions = computed(() =>
  (predictions.value?.product_results || []).map((p) => ({
    label: `${p.product_name || p.product} (${p.product})`,
    value: p.product,
  }))
)

const simProduct = computed(() => {
  const list = predictions.value?.product_results || []
  if (!list.length) return null
  return list.find((p) => p.product === simSku.value) || list[0]
})

const simCurve = computed(() => simProduct.value?.curve || predictions.value?.price_demand_curve || [])
const simPoint = computed(() => simCurve.value[simIndex.value] || simCurve.value[0] || null)

const revDeltaPct = computed(() => {
  const base = Number(simProduct.value?.expected_revenue || 0)
  const curr = Number(simPoint.value?.revenue || 0)
  if (base <= 0) return 0
  return ((curr - base) / base) * 100
})

function snapToOptimal() {
  if (!simProduct.value || !simCurve.value.length) return
  const target = Number(simProduct.value.optimal_price)
  let bestIdx = 0
  let bestDiff = Infinity
  simCurve.value.forEach((pt, idx) => {
    const diff = Math.abs(Number(pt.price) - target)
    if (diff < bestDiff) {
      bestDiff = diff
      bestIdx = idx
    }
  })
  simIndex.value = bestIdx
}

watch(simSku, (val) => {
  if (val) selectedProduct.value = val
  snapToOptimal()
})

watch(selectedProduct, (val) => {
  if (val !== 'all') simSku.value = val
})

async function applySimulatedPrice() {
  if (!simProduct.value || !simPoint.value) return
  applyingSim.value = true
  try {
    await productsStore.applyRecommendedPrice(simProduct.value.product, simPoint.value.price)
    toast.success(`Applied $${simPoint.value.price} to ${simProduct.value.product_name || simProduct.value.product}`)
  } catch (err) {
    toast.error(err.response?.data?.detail || 'Could not update catalog price')
  } finally {
    applyingSim.value = false
  }
}

const kpiItems = computed(() => {
  const p = predictions.value
  if (!p) return []
  const r2 = p.model_summary?.metrics?.r2
  const fitBadge = r2 != null ? `${Math.max(0, Math.round(r2 * 100))}% fit score` : null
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
      tone: 'pos',
      sub: p.model_summary?.metrics?.mae != null ? `±${p.model_summary.metrics.mae} units/day typical margin` : 'Forecast ready',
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

const activeCurve = computed(() => {
  if (!predictions.value) return []
  return selectedProduct.value === 'all'
    ? predictions.value.price_demand_curve || []
    : predictions.value.product_results?.find((p) => p.product === selectedProduct.value)?.curve || []
})

const curveChartOption = computed(() => {
  const curve = activeCurve.value
  const labels = curve.map((p) => `$${p.price}`)

  const markLines = []
  if (selectedProduct.value !== 'all' && simProduct.value) {
    const optLabel = `$${simProduct.value.optimal_price}`
    if (labels.includes(optLabel)) {
      markLines.push({
        xAxis: optLabel,
        label: { formatter: 'Optimal', color: '#10b981', fontSize: 10.5 },
        lineStyle: { color: '#10b981', type: 'dashed', width: 1.5 },
      })
    }
    if (simPoint.value && simSku.value === selectedProduct.value) {
      const simLabel = `$${simPoint.value.price}`
      if (labels.includes(simLabel) && simLabel !== optLabel) {
        markLines.push({
          xAxis: simLabel,
          label: { formatter: 'Simulated', color: '#fbbf24', fontSize: 10.5 },
          lineStyle: { color: '#fbbf24', type: 'solid', width: 1.5 },
        })
      }
    }
  }

  return {
    legend: { show: true },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: labels,
    },
    yAxis: [
      {
        type: 'value',
        position: 'left',
        axisLabel: { formatter: (v) => `$${v}` },
      },
      {
        type: 'value',
        position: 'right',
        splitLine: { show: false },
        axisLabel: { formatter: (v) => `${v} u` },
      },
    ],
    series: [
      {
        name: 'Daily Revenue ($)',
        type: 'line',
        yAxisIndex: 0,
        smooth: 0.35,
        symbol: 'none',
        data: curve.map((p) => Number(p.revenue || 0)),
        lineStyle: { width: 2.6, color: '#10b981' },
        itemStyle: { color: '#10b981' },
        areaStyle: {
          color: {
            type: 'linear',
            x: 0,
            y: 0,
            x2: 0,
            y2: 1,
            colorStops: [
              { offset: 0, color: 'rgba(16, 185, 129, 0.28)' },
              { offset: 1, color: 'rgba(16, 185, 129, 0.0)' },
            ],
          },
        },
        markLine: markLines.length
          ? { symbol: ['none', 'none'], silent: true, data: markLines }
          : undefined,
      },
      {
        name: 'Units Sold',
        type: 'line',
        yAxisIndex: 1,
        smooth: 0.35,
        symbol: 'none',
        data: curve.map((p) => Number(p.predicted_demand || 0)),
        lineStyle: { width: 2, type: 'dashed', color: '#6366f1' },
        itemStyle: { color: '#6366f1' },
      },
    ],
  }
})

function buildInlineChartOption(spec) {
  const isBar = (spec.chart_type || 'bar') === 'bar'
  return {
    grid: { top: 14, right: 10, bottom: 20, left: 8, containLabel: true },
    xAxis: {
      type: 'category',
      data: spec.labels || [],
    },
    yAxis: {
      type: 'value',
    },
    series: (spec.datasets || []).map((ds, idx) => ({
      name: ds.label || `Series ${idx + 1}`,
      type: isBar ? 'bar' : 'line',
      smooth: 0.3,
      barMaxWidth: 24,
      data: ds.data || [],
      itemStyle: {
        color: idx === 0 ? '#10b981' : '#6366f1',
        borderRadius: isBar ? [4, 4, 0, 0] : 0,
      },
    })),
  }
}

const samplePoints = computed(() => {
  const curve = activeCurve.value
  if (!curve.length) return []
  const step = Math.max(1, Math.floor(curve.length / 10))
  return curve.filter((_, i) => i % step === 0)
})

const productColumns = computed(() => {
  const cols = [
    {
      title: 'Product',
      key: 'product',
      render: (r) => h('div', { style: 'display:flex;flex-direction:column;gap:3px' }, [
        h('strong', { style: 'font-weight:600;color:var(--ink)' }, r.product_name || r.product),
        h('span', { class: 'pi-sku-pill', style: 'width:fit-content' }, r.product),
      ]),
    },
    {
      title: 'Recommended',
      key: 'optimal_price',
      render: (r) => h('strong', { class: 'pi-mono', style: 'color:var(--brand)' }, `$${r.optimal_price}`),
    },
    {
      title: 'Stock-Safe Price',
      key: 'inventory_adjusted_price',
      render: (r) => h('span', { class: 'pi-mono' }, r.inventory_adjusted_price != null ? `$${r.inventory_adjusted_price}` : '—'),
    },
    {
      title: 'Daily Volume',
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

  cols.push({
    title: '',
    key: 'actions',
    align: 'right',
    render: (r) => h('div', { style: 'display:flex;gap:6px;justify-content:flex-end' }, [
      h(
        NButton,
        {
          size: 'tiny',
          quaternary: true,
          onClick: () => {
            simSku.value = r.product
            selectedProduct.value = r.product
          },
        },
        { default: () => 'Simulate' }
      ),
      ...(authStore.canManage
        ? [
            h(
              NButton,
              {
                size: 'tiny',
                type: 'primary',
                secondary: true,
                onClick: () => applyPrice(r.product, r.inventory_adjusted_price ?? r.optimal_price),
              },
              { default: () => 'Apply' }
            ),
          ]
        : []),
    ]),
  })

  return cols
})

const curveColumns = computed(() => {
  const cols = [
    { title: 'Candidate Price', key: 'price', render: (r) => h('span', { class: 'pi-mono' }, `$${r.price}`) },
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

async function confirmProposal(prop) {
  prop.confirming = true
  try {
    const res = await api.post('/predictions/chat/confirm-action', {
      action_type: prop.action_type,
      params: prop.params,
    })
    prop.confirmed = true
    toast.success(res.data.message || 'Action applied.')
  } catch (err) {
    toast.error(err.response?.data?.detail || 'Failed to apply proposed action')
  } finally {
    prop.confirming = false
  }
}

async function applyPrice(productId, price) {
  try {
    await productsStore.applyRecommendedPrice(productId, price)
    toast.success(`Updated ${productId} base price to $${price}`)
  } catch (err) {
    toast.error(err.response?.data?.detail || 'Could not apply price')
  }
}

onMounted(async () => {
  try {
    predictions.value = await predictionsStore.getPredictions(uniqueId)
    if (predictions.value?.product_results?.length) {
      simSku.value = predictions.value.product_results[0].product
      await nextTick()
      snapToOptimal()
    }
  } catch {
    error.value = 'Failed to load price recommendations'
  } finally {
    loading.value = false
  }
})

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
  height: 32px;
  padding: 0 12px;
  border-radius: 999px;
  background: var(--brand-soft);
  border: 1px solid var(--brand-border);
  color: var(--brand);
  font-size: 12px;
  font-weight: 600;
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.loading-box {
  padding: 64px 24px;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  color: var(--ink-3);
}

/* Live Price Simulator Card */
.sim-card {
  margin-bottom: 20px;
  position: relative;
  overflow: hidden;
  border-color: var(--brand-border);
  background:
    radial-gradient(ellipse 520px 220px at 8% 0%, var(--brand-soft), transparent 70%),
    var(--surface);
}

.sim-eyebrow {
  font-family: var(--font-mono);
  font-size: 10px;
  font-weight: 700;
  letter-spacing: 0.1em;
  color: var(--brand);
  margin-bottom: 3px;
}

.sim-top {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 16px;
  flex-wrap: wrap;
  margin-bottom: 20px;
}

.sim-controls {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

.sim-slider-band {
  display: grid;
  grid-template-columns: 220px minmax(0, 1fr);
  gap: 24px;
  align-items: center;
  padding: 18px 20px;
  border-radius: var(--radius-sm);
  background: var(--bg-subtle);
  border: 1px solid var(--hairline);
  margin-bottom: 16px;
}

.sim-price-readout {
  display: flex;
  flex-direction: column;
  gap: 4px;
}

.sim-readout-label {
  font-size: 11px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--ink-3);
}

.sim-price-big {
  font-size: 32px;
  font-weight: 700;
  letter-spacing: -0.03em;
  color: var(--ink);
  line-height: 1.05;
}

.sim-delta-pill {
  display: inline-flex;
  width: fit-content;
  font-size: 10.5px;
  font-weight: 600;
  padding: 2px 8px;
  border-radius: 999px;
}

.sim-delta-pill.is-opt {
  background: var(--brand-soft);
  color: var(--brand);
  border: 1px solid var(--brand-border);
}

.sim-delta-pill.is-diff {
  background: var(--warn-soft);
  color: var(--warn);
  border: 1px solid var(--warn-border);
}

.sim-range-col {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.yukti-slider {
  width: 100%;
  height: 7px;
  appearance: none;
  border-radius: 999px;
  background: var(--hairline-strong);
  outline: none;
  cursor: pointer;
}

.yukti-slider::-webkit-slider-thumb {
  appearance: none;
  width: 22px;
  height: 22px;
  border-radius: 50%;
  background: var(--brand);
  border: 3px solid var(--surface);
  box-shadow: 0 0 0 4px var(--brand-ring), 0 4px 10px rgba(0, 0, 0, 0.35);
  cursor: grab;
  transition: transform 0.12s ease;
}

.yukti-slider::-webkit-slider-thumb:active {
  cursor: grabbing;
  transform: scale(1.12);
}

.sim-scale {
  display: flex;
  justify-content: space-between;
  font-size: 11px;
  color: var(--ink-3);
}

.sim-scale-opt {
  color: var(--brand);
  font-weight: 600;
}

.sim-metrics {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
}

.sim-metrics.three-cols {
  grid-template-columns: repeat(3, 1fr);
}

.sim-metric-box {
  padding: 13px 15px;
  border-radius: var(--radius-sm);
  background: var(--bg-subtle);
  border: 1px solid var(--hairline);
  display: flex;
  flex-direction: column;
  gap: 3px;
}

.sim-metric-box.highlight {
  background: var(--brand-soft);
  border-color: var(--brand-border);
}

.sim-m-label {
  font-size: 11px;
  font-weight: 600;
  color: var(--ink-3);
}

.sim-m-val {
  font-family: var(--font-display);
  font-size: 20px;
  font-weight: 700;
  color: var(--ink);
  letter-spacing: -0.02em;
}

.sim-m-sub {
  font-size: 11px;
  color: var(--ink-3);
}

.pos-txt {
  color: var(--brand);
  font-weight: 600;
}

.muted-txt {
  color: var(--ink-3);
}

/* Segmented Controls */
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

.seg-btn.active {
  background: var(--surface-raised);
  color: var(--ink);
  box-shadow: var(--shadow-xs);
}

/* Main Stage */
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
  background: var(--bg-subtle);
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
  max-height: 740px;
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
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--brand);
  box-shadow: 0 0 10px var(--brand);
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
  background: var(--bg-subtle);
}

.advisor-empty {
  padding: 10px 4px;
}

.advisor-empty-title {
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--ink-3);
  margin-bottom: 10px;
}

.suggestion-list {
  display: flex;
  flex-direction: column;
  gap: 7px;
}

.suggestion-pill {
  border: 1px solid var(--hairline);
  background: var(--surface);
  color: var(--ink-2);
  padding: 9px 12px;
  border-radius: 9px;
  font-size: 12.5px;
  text-align: left;
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 8px;
  transition: border-color 0.14s, color 0.14s;
}

.suggestion-pill:hover {
  border-color: var(--brand-border);
  color: var(--brand);
}

.pill-ico {
  color: var(--brand);
  flex-shrink: 0;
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
  border-radius: 12px;
  font-size: 12.5px;
  line-height: 1.5;
}

.chat-row.user .chat-bubble {
  background: var(--brand-solid);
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

.chat-charts {
  margin-top: 10px;
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.chat-chart-box {
  background: var(--bg-subtle);
  border: 1px solid var(--hairline);
  border-radius: 8px;
  padding: 10px;
}

.chat-chart-title {
  font-size: 11px;
  font-weight: 600;
  color: var(--ink-2);
  margin-bottom: 6px;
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
  border-radius: 8px;
  background: var(--brand-soft);
  border: 1px solid var(--brand-border);
}

.proposal-summary {
  font-size: 11.5px;
  font-weight: 500;
  color: var(--ink);
}

.typing {
  display: inline-flex;
  gap: 4px;
  padding: 12px 14px;
}

.typing span {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--ink-3);
  animation: pulseDot 1.2s infinite ease-in-out;
}

.typing span:nth-child(2) {
  animation-delay: 0.2s;
}

.typing span:nth-child(3) {
  animation-delay: 0.4s;
}

@keyframes pulseDot {
  0%, 80%, 100% { opacity: 0.3; transform: scale(0.85); }
  40% { opacity: 1; transform: scale(1.1); }
}

.quick-chips {
  padding: 8px 12px;
  border-top: 1px solid var(--hairline);
  display: flex;
  gap: 6px;
  overflow-x: auto;
}

.mini-chip {
  border: 1px solid var(--hairline);
  background: var(--bg-subtle);
  color: var(--ink-3);
  padding: 4px 9px;
  border-radius: 999px;
  font-size: 11px;
  white-space: nowrap;
  cursor: pointer;
}

.mini-chip:hover {
  border-color: var(--brand-border);
  color: var(--brand);
}

.advisor-input {
  padding: 12px;
  border-top: 1px solid var(--hairline);
  display: flex;
  gap: 8px;
}

@media (max-width: 1100px) {
  .insights-stage {
    grid-template-columns: 1fr;
  }
  .sim-slider-band {
    grid-template-columns: 1fr;
  }
  .sim-metrics,
  .sim-metrics.three-cols {
    grid-template-columns: repeat(2, 1fr);
  }
  .advisor-dock {
    position: static;
    height: 520px;
  }
}
</style>
