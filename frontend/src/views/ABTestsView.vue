<template>
  <div class="page">
    <AppNav />
    <div class="content">
      <div class="page-header">
        <div>
          <p class="section-kicker">Price Experimentation</p>
          <h1>A/B Price Testing Tracker</h1>
          <p class="subtitle">Compare Option A vs Option B prices on live orders to see which earns more</p>
        </div>
        <div style="display: flex; gap: 10px">
          <n-button @click="loadData">Refresh</n-button>
          <n-button v-if="authStore.canManage" type="primary" @click="openCreateModal">New Price Test</n-button>
        </div>
      </div>

      <n-alert v-if="notice" type="success" closable @close="notice = null" style="margin-bottom: 16px">
        {{ notice }}
      </n-alert>
      <n-alert v-if="error" type="error" closable @close="error = null" style="margin-bottom: 16px">
        {{ error }}
      </n-alert>

      <div class="stats-grid" style="margin-bottom: 20px">
        <div class="stat-card">
          <p class="stat-label">Total Experiments</p>
          <p class="stat-value">{{ tests.length }}</p>
        </div>
        <div class="stat-card">
          <p class="stat-label">Running</p>
          <p class="stat-value">{{ tests.filter((t) => t.status === 'running').length }}</p>
        </div>
        <div class="stat-card">
          <p class="stat-label">Significant Winners</p>
          <p class="stat-value">{{ tests.filter((t) => t.is_significant).length }}</p>
        </div>
      </div>

      <n-spin :show="abStore.loading">
        <div v-if="!tests.length" class="empty-card">
          <h3>No A/B price tests yet</h3>
          <p>Create an experiment to test a new recommended price against your current baseline price.</p>
          <n-button type="primary" @click="openCreateModal">Create Your First Test</n-button>
        </div>

        <div v-else class="tests-list">
          <div v-for="test in tests" :key="test.id" class="test-card">
            <div class="test-header">
              <div>
                <div style="display: flex; align-items: center; gap: 10px; flex-wrap: wrap">
                  <h3 class="test-title">{{ test.name }}</h3>
                  <n-tag :type="test.status === 'running' ? 'info' : 'success'" size="small">
                    {{ test.status.toUpperCase() }}
                  </n-tag>
                  <n-tag v-if="test.is_significant" type="success" size="small">
                    Clear Winner ({{ Math.round((1 - test.p_value) * 100) }}% confidence)
                  </n-tag>
                  <n-tag v-else size="small">
                    {{ test.p_value !== null ? `Needs more data (${Math.round((1 - test.p_value) * 100)}% confidence)` : 'Gathering daily data' }}
                  </n-tag>
                </div>
                <p class="test-meta">
                  Product: <strong>{{ test.product_name }} ({{ test.product_id }})</strong> ·
                  Metric: <strong>{{ test.target_metric }}</strong> ·
                  Started: {{ test.start_date }}
                  <span v-if="test.end_date"> · Ended: {{ test.end_date }}</span>
                </p>
              </div>
              <div v-if="authStore.canManage" class="test-actions">
                <n-button
                  v-if="test.status === 'running'"
                  size="small"
                  @click="handleSwitch(test)"
                >
                  Switch to Variant {{ test.active_variant === 'A' ? 'B' : 'A' }}
                </n-button>
                <n-button
                  v-if="test.status === 'running'"
                  type="primary"
                  size="small"
                  @click="handleComplete(test)"
                >
                  Complete &amp; Apply Winner
                </n-button>
                <n-button quaternary type="error" size="small" @click="handleDelete(test.id)">
                  Delete
                </n-button>
              </div>
            </div>

            <div class="variants-grid">
              <div class="variant-box" :class="{ active: test.active_variant === 'A' && test.status === 'running', winner: test.winner === 'A' }">
                <div class="variant-top">
                  <span class="variant-label">Variant A (Control)</span>
                  <n-tag v-if="test.active_variant === 'A' && test.status === 'running'" type="info" size="tiny">LIVE</n-tag>
                  <n-tag v-if="test.winner === 'A'" type="success" size="tiny">WINNER</n-tag>
                </div>
                <p class="variant-price">${{ test.variant_a.price }}</p>
                <div class="variant-metrics">
                  <span>Orders: <strong>{{ test.variant_a.orders }}</strong> ({{ test.variant_a.days_observed }}d)</span>
                  <span>Units: <strong>{{ test.variant_a.units_sold }}</strong></span>
                  <span>Revenue: <strong>${{ test.variant_a.total_revenue }}</strong></span>
                  <span>Avg/day: <strong>${{ test.variant_a.avg_daily_revenue }}</strong></span>
                </div>
              </div>

              <div class="variant-box" :class="{ active: test.active_variant === 'B' && test.status === 'running', winner: test.winner === 'B' }">
                <div class="variant-top">
                  <span class="variant-label">Variant B (Challenger)</span>
                  <n-tag v-if="test.active_variant === 'B' && test.status === 'running'" type="info" size="tiny">LIVE</n-tag>
                  <n-tag v-if="test.winner === 'B'" type="success" size="tiny">WINNER</n-tag>
                </div>
                <p class="variant-price">${{ test.variant_b.price }}</p>
                <div class="variant-metrics">
                  <span>Orders: <strong>{{ test.variant_b.orders }}</strong> ({{ test.variant_b.days_observed }}d)</span>
                  <span>Units: <strong>{{ test.variant_b.units_sold }}</strong></span>
                  <span>Revenue: <strong>${{ test.variant_b.total_revenue }}</strong></span>
                  <span>Avg/day: <strong>${{ test.variant_b.avg_daily_revenue }}</strong></span>
                </div>
              </div>

              <div class="lift-box">
                <p class="variant-label">Variant B Lift</p>
                <p class="lift-value" :class="{ positive: test.lift_pct > 0, negative: test.lift_pct < 0 }">
                  {{ test.lift_pct > 0 ? '+' : '' }}{{ test.lift_pct }}%
                </p>
                <p class="lift-sub">
                  Leading: <strong>{{ test.recommended_winner === 'insufficient_data' ? 'Need data for both A & B' : `Variant ${test.recommended_winner}` }}</strong>
                </p>
              </div>
            </div>
          </div>
        </div>
      </n-spin>

      <n-modal v-model:show="showModal" preset="card" title="New A/B Price Test" style="max-width: 520px">
        <n-form label-placement="top">
          <n-form-item label="Product">
            <n-select v-model:value="form.product_id" :options="productOptions" placeholder="Select a product" />
          </n-form-item>
          <n-form-item label="Experiment Name">
            <n-input v-model:value="form.name" placeholder="e.g. Espresso Beans Q4 Price Test" />
          </n-form-item>
          <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 12px">
            <n-form-item label="Variant A Price ($)">
              <n-input-number v-model:value="form.variant_a_price" :min="0.01" :precision="2" style="width: 100%" />
            </n-form-item>
            <n-form-item label="Variant B Price ($)">
              <n-input-number v-model:value="form.variant_b_price" :min="0.01" :precision="2" style="width: 100%" />
            </n-form-item>
          </div>
          <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 12px">
            <n-form-item label="Target Metric">
              <n-select
                v-model:value="form.target_metric"
                :options="[
                  { label: 'Revenue', value: 'revenue' },
                  { label: 'Profit', value: 'profit' },
                  { label: 'Units Sold', value: 'units' },
                ]"
              />
            </n-form-item>
            <n-form-item label="Start Date">
              <n-input v-model:value="form.start_date" placeholder="YYYY-MM-DD" />
            </n-form-item>
          </div>
          <n-form-item>
            <n-checkbox v-model:checked="form.apply_active_price">
              Update product base price to Variant A immediately
            </n-checkbox>
          </n-form-item>
        </n-form>
        <template #footer>
          <div style="display: flex; justify-content: flex-end; gap: 10px">
            <n-button @click="showModal = false">Cancel</n-button>
            <n-button type="primary" :loading="submitting" @click="handleCreate">Start Test</n-button>
          </div>
        </template>
      </n-modal>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import AppNav from '@/components/AppNav.vue'
import { useABTestsStore } from '@/stores/abTests'
import { useAuthStore } from '@/stores/auth'
import { useProductsStore } from '@/stores/products'
import {
  NAlert,
  NButton,
  NCheckbox,
  NForm,
  NFormItem,
  NInput,
  NInputNumber,
  NModal,
  NSelect,
  NSpin,
  NTag,
} from 'naive-ui'

const abStore = useABTestsStore()
const authStore = useAuthStore()
const productsStore = useProductsStore()

const showModal = ref(false)
const submitting = ref(false)
const notice = ref(null)
const error = ref(null)

const form = ref({
  product_id: null,
  name: '',
  variant_a_price: 20,
  variant_b_price: 24,
  target_metric: 'revenue',
  start_date: new Date().toISOString().slice(0, 10),
  apply_active_price: true,
})

const tests = computed(() => abStore.tests)
const productOptions = computed(() =>
  (productsStore.products || []).map((p) => ({
    label: `${p.product_name} (${p.product_id}) — $${p.base_price ?? 'N/A'}`,
    value: p.product_id,
  }))
)

async function loadData() {
  error.value = null
  try {
    await Promise.all([abStore.fetchTests(), productsStore.fetchProducts()])
  } catch (e) {
    error.value = e.response?.data?.detail || 'Failed to load A/B tests'
  }
}

function openCreateModal() {
  const first = productsStore.products?.[0]
  form.value = {
    product_id: first?.product_id || null,
    name: first ? `${first.product_name} Price Test` : '',
    variant_a_price: first?.base_price || 20,
    variant_b_price: first?.base_price ? Number((first.base_price * 1.1).toFixed(2)) : 24,
    target_metric: 'revenue',
    start_date: new Date().toISOString().slice(0, 10),
    apply_active_price: true,
  }
  showModal.value = true
}

async function handleCreate() {
  if (!form.value.product_id || !form.value.name) {
    error.value = 'Please select a product and enter an experiment name.'
    return
  }
  submitting.value = true
  error.value = null
  try {
    await abStore.createTest(form.value)
    showModal.value = false
    notice.value = 'A/B price test started.'
  } catch (e) {
    error.value = e.response?.data?.detail || 'Failed to create A/B test'
  } finally {
    submitting.value = false
  }
}

async function handleSwitch(test) {
  const next = test.active_variant === 'A' ? 'B' : 'A'
  try {
    await abStore.switchVariant(test.id, next, true)
    notice.value = `Switched "${test.name}" live price to Variant ${next}.`
  } catch (e) {
    error.value = e.response?.data?.detail || 'Failed to switch variant'
  }
}

async function handleComplete(test) {
  try {
    const res = await abStore.completeTest(test.id, null, true)
    notice.value = `Test "${test.name}" completed. Winner: Variant ${res.winner}.`
  } catch (e) {
    error.value = e.response?.data?.detail || 'Failed to complete test'
  }
}

async function handleDelete(id) {
  try {
    await abStore.deleteTest(id)
    notice.value = 'Experiment deleted.'
  } catch (e) {
    error.value = e.response?.data?.detail || 'Failed to delete test'
  }
}

onMounted(loadData)
</script>

<style scoped>
.empty-card, .test-card {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-md);
  padding: 22px;
}
.empty-card { text-align: center; padding: 48px 24px; }
.empty-card p { color: var(--text-secondary); margin-bottom: 16px; }
.tests-list { display: flex; flex-direction: column; gap: 16px; }
.test-header { display: flex; justify-content: space-between; align-items: flex-start; gap: 16px; flex-wrap: wrap; margin-bottom: 16px; }
.test-title { margin: 0; font-size: 16px; font-weight: 700; color: var(--text-primary); }
.test-meta { margin: 6px 0 0; font-size: 13px; color: var(--text-secondary); }
.test-actions { display: flex; gap: 8px; flex-wrap: wrap; }
.variants-grid { display: grid; grid-template-columns: 1fr 1fr 220px; gap: 14px; }
.variant-box, .lift-box {
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 14px;
  background: var(--surface-2);
}
.variant-box.active { border-color: var(--primary); }
.variant-box.winner { border-color: #18a058; background: rgba(24, 160, 88, 0.06); }
.variant-top { display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px; }
.variant-label { font-size: 12px; font-weight: 700; color: var(--text-secondary); text-transform: uppercase; letter-spacing: .04em; }
.variant-price { font-size: 24px; font-weight: 800; color: var(--text-primary); margin: 4px 0 10px; }
.variant-metrics { display: grid; grid-template-columns: 1fr 1fr; gap: 6px; font-size: 12px; color: var(--text-secondary); }
.lift-box { display: flex; flex-direction: column; justify-content: center; align-items: center; text-align: center; }
.lift-value { font-size: 28px; font-weight: 800; margin: 6px 0; color: var(--text-primary); }
.lift-value.positive { color: #18a058; }
.lift-value.negative { color: #d03050; }
.lift-sub { font-size: 12px; color: var(--text-secondary); margin: 0; }
@media (max-width: 860px) { .variants-grid { grid-template-columns: 1fr; } }
</style>
