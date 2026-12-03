<template>
  <AppShell
    section="Sales &amp; Orders"
    title="Sales &amp; Orders"
    subtitle="Record customer purchases, import historical CSVs, and mark holidays or store closures."
  >
    <template #actions>
      <n-button @click="ordersStore.downloadTemplate()">
        <template #icon><n-icon><DownloadOutline /></n-icon></template>
        CSV Template
      </n-button>
      <n-button @click="showImport = !showImport">
        <template #icon><n-icon><CloudUploadOutline /></n-icon></template>
        Import CSV
      </n-button>
      <n-button type="primary" @click="showOrderForm = true">+ New Order</n-button>
    </template>

    <KpiStrip :items="kpiItems" />

    <!-- CSV Import Drawer -->
    <div v-if="showImport" class="pi-surface-pad" style="margin-bottom: 18px">
      <div class="pi-section-head" style="margin-bottom: 8px">
        <div>
          <h2 class="pi-section-title">Import Historical Orders</h2>
          <p class="pi-section-sub">
            Each row represents one line item. Rows sharing the same customer email and timestamp are grouped into a single order.
          </p>
        </div>
        <n-button text size="tiny" @click="showImport = false">Close</n-button>
      </div>
      <n-upload accept=".csv" :default-upload="false" @change="handleImport">
        <n-button size="small">Choose CSV File</n-button>
      </n-upload>
      <div v-if="importResult" class="pi-banner info" style="margin-top: 12px; margin-bottom: 0">
        <span>
          Imported <strong>{{ importResult.orders_created }}</strong> order(s)
          <template v-if="importResult.errors?.length"> · {{ importResult.errors.join(' · ') }}</template>
        </span>
      </div>
      <div v-if="importError" class="pi-banner danger" style="margin-top: 12px; margin-bottom: 0">
        <span>{{ importError }}</span>
      </div>
    </div>

    <!-- Main Tabbed Surface -->
    <div class="pi-surface">
      <div class="tabs-bar">
        <button
          v-for="t in tabItems"
          :key="t.key"
          class="tab-btn"
          :class="{ active: activeTab === t.key }"
          @click="activeTab = t.key"
        >
          {{ t.label }}
        </button>
      </div>

      <!-- Recent Orders -->
      <div v-if="activeTab === 'orders'">
        <n-data-table
          :columns="orderColumns"
          :data="orders"
          :pagination="{ pageSize: 18 }"
          :bordered="false"
          :striped="true"
        />
      </div>

      <!-- Sales Analytics -->
      <div v-else-if="activeTab === 'analytics'" style="padding: 20px 24px">
        <div class="pi-section-head">
          <div>
            <h2 class="pi-section-title">Sales Over Time</h2>
            <p class="pi-section-sub">Aggregated order totals by period</p>
          </div>
          <n-radio-group v-model:value="granularity" size="small" @update:value="fetchAggregated">
            <n-radio-button value="daily">Daily</n-radio-button>
            <n-radio-button value="weekly">Weekly</n-radio-button>
            <n-radio-button value="monthly">Monthly</n-radio-button>
          </n-radio-group>
        </div>
        <div style="height: 300px"><canvas ref="chartCanvas"></canvas></div>
      </div>

      <!-- By Product -->
      <div v-else-if="activeTab === 'products'">
        <n-data-table :columns="productColumns" :data="byProduct" :bordered="false" :striped="true" />
      </div>

      <!-- Customers -->
      <div v-else-if="activeTab === 'customers'">
        <n-data-table :columns="customerColumns" :data="customers" :bordered="false" :striped="true" />
      </div>

      <!-- Business Calendar -->
      <div v-else-if="activeTab === 'calendar'" style="padding: 20px 24px">
        <div style="margin-bottom: 16px">
          <h2 class="pi-section-title">Holidays, Festivals &amp; Store Closures</h2>
          <p class="pi-section-sub">
            Closed days are skipped during nightly accuracy checks; holidays and festivals help explain demand spikes.
          </p>
        </div>
        <div v-if="authStore.canManage" class="calendar-form">
          <n-input v-model:value="calendarForm.date" placeholder="YYYY-MM-DD" style="width: 150px" />
          <n-checkbox v-model:checked="calendarForm.is_closed">Closed</n-checkbox>
          <n-checkbox v-model:checked="calendarForm.is_holiday">Holiday</n-checkbox>
          <n-checkbox v-model:checked="calendarForm.is_festival">Festival</n-checkbox>
          <n-input v-model:value="calendarForm.note" placeholder="Optional note (e.g. Summer Sale)" style="flex: 1; min-width: 180px" />
          <n-button type="primary" @click="saveCalendar">Save Date</n-button>
        </div>
        <n-data-table :columns="calendarColumns" :data="calendarEntries" :bordered="false" :striped="true" size="small" />
      </div>
    </div>

    <!-- New Order Modal -->
    <n-modal v-model:show="showOrderForm" preset="card" title="Record New Order" style="width: 680px; max-height: 90vh; overflow-y: auto">
      <n-form label-placement="top">
        <n-grid :cols="2" :x-gap="14">
          <n-form-item-gi label="Customer Name">
            <n-input v-model:value="orderForm.customer_name" placeholder="Jane Doe" />
          </n-form-item-gi>
          <n-form-item-gi label="Customer Email">
            <n-input v-model:value="orderForm.customer_email" placeholder="jane@example.com" />
          </n-form-item-gi>
          <n-form-item-gi label="Order Timestamp">
            <n-date-picker v-model:value="orderForm.order_time" type="datetime" style="width: 100%" />
          </n-form-item-gi>
          <n-form-item-gi label="Sales Channel">
            <n-select v-model:value="orderForm.channel" :options="channelOptions" clearable />
          </n-form-item-gi>
          <n-form-item-gi :span="2">
            <n-checkbox v-model:checked="orderForm.is_promotion">Promotional discount applied</n-checkbox>
          </n-form-item-gi>
        </n-grid>

        <n-divider>Line Items</n-divider>

        <div v-for="(item, i) in orderForm.line_items" :key="i" class="line-item-row">
          <n-select
            v-model:value="item.product_id"
            :options="productOptions"
            placeholder="Select product"
            style="flex: 2"
            @update:value="(v) => autoFillPrice(v, i)"
          />
          <n-input-number v-model:value="item.quantity" :min="1" placeholder="Qty" style="width: 82px" />
          <n-input-number v-model:value="item.unit_price" :min="0" :step="0.01" placeholder="Price" style="width: 110px" />
          <n-input-number v-if="!authStore.isEmployee" v-model:value="item.unit_cost" :min="0" :step="0.01" placeholder="Cost" style="width: 110px" />
          <n-input-number v-model:value="item.inventory_level" :min="0" placeholder="Stock" style="width: 92px" />
          <n-button circle quaternary :disabled="orderForm.line_items.length === 1" @click="removeItem(i)">✕</n-button>
        </div>

        <n-button dashed block style="margin-top: 10px" @click="addItem">+ Add Line Item</n-button>

        <div class="order-totals pi-mono">
          <span>Subtotal: <strong>${{ orderTotal.toFixed(2) }}</strong></span>
          <span v-if="!authStore.isEmployee" style="margin-left: 20px">Est. Profit: <strong>${{ orderProfit.toFixed(2) }}</strong></span>
        </div>

        <n-alert v-if="orderError" type="error" style="margin-top: 12px">{{ orderError }}</n-alert>
      </n-form>
      <template #footer>
        <div style="display: flex; justify-content: flex-end; gap: 10px">
          <n-button @click="showOrderForm = false">Cancel</n-button>
          <n-button type="primary" :loading="submitting" @click="submitOrder">Save Order</n-button>
        </div>
      </template>
    </n-modal>

    <!-- Order Detail Modal -->
    <n-modal v-model:show="showDetail" preset="card" :title="`Order ${selectedOrder?.order_id?.slice(0, 8) || ''}`" style="width: 540px">
      <div v-if="selectedOrder">
        <n-descriptions bordered :column="2" size="small">
          <n-descriptions-item label="Customer">{{ selectedOrder.customer_name || 'Guest' }}</n-descriptions-item>
          <n-descriptions-item label="Email">{{ selectedOrder.customer_email || '—' }}</n-descriptions-item>
          <n-descriptions-item label="Date">{{ new Date(selectedOrder.order_time).toLocaleString() }}</n-descriptions-item>
          <n-descriptions-item label="Channel">{{ selectedOrder.channel || '—' }}</n-descriptions-item>
          <n-descriptions-item label="Revenue">${{ selectedOrder.total_revenue?.toFixed(2) }}</n-descriptions-item>
          <n-descriptions-item v-if="!authStore.isEmployee" label="Profit">
            {{ selectedOrder.total_profit != null ? `$${selectedOrder.total_profit.toFixed(2)}` : '—' }}
          </n-descriptions-item>
        </n-descriptions>
        <n-divider>Items</n-divider>
        <n-data-table
          :columns="[
            { title: 'SKU', key: 'product_id', render: (r) => h('span', { class: 'pi-sku-pill' }, r.product_id) },
            { title: 'Qty', key: 'quantity' },
            { title: 'Unit Price', key: 'unit_price', render: (r) => h('span', { class: 'pi-mono' }, `$${r.unit_price}`) },
            { title: 'Line Total', key: 'total', render: (r) => h('strong', { class: 'pi-mono' }, `$${(r.quantity * r.unit_price).toFixed(2)}`) },
          ]"
          :data="selectedOrder.items"
          :bordered="false"
          size="small"
        />
      </div>
    </n-modal>
  </AppShell>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, computed, watch, h, nextTick } from 'vue'
import { useAuthStore } from '@/stores/auth'
import { useOrdersStore } from '@/stores/orders'
import { useProductsStore } from '@/stores/products'
import {
  NAlert,
  NButton,
  NCheckbox,
  NDataTable,
  NDatePicker,
  NDescriptions,
  NDescriptionsItem,
  NDivider,
  NForm,
  NFormItemGi,
  NGrid,
  NIcon,
  NInput,
  NInputNumber,
  NModal,
  NPopconfirm,
  NRadioButton,
  NRadioGroup,
  NSelect,
  NTag,
  NUpload,
} from 'naive-ui'
import { CloudUploadOutline, DownloadOutline } from '@vicons/ionicons5'
import AppShell from '@/components/AppShell.vue'
import KpiStrip from '@/components/KpiStrip.vue'
import api from '@/services/api'

const authStore = useAuthStore()
const ordersStore = useOrdersStore()
const productsStore = useProductsStore()

const orders = ref([])
const byProduct = ref([])
const customers = ref([])
const aggregated = ref([])
const calendarEntries = ref([])
const summary = ref(null)
const products = ref([])
const activeTab = ref('orders')
const granularity = ref('daily')
const showOrderForm = ref(false)
const showImport = ref(false)
const showDetail = ref(false)
const selectedOrder = ref(null)
const submitting = ref(false)
const orderError = ref(null)
const importResult = ref(null)
const importError = ref(null)
const chartCanvas = ref(null)
let chartInstance = null

const tabItems = [
  { key: 'orders', label: 'Recent Orders' },
  { key: 'analytics', label: 'Sales Over Time' },
  { key: 'products', label: 'By Product' },
  { key: 'customers', label: 'Customers' },
  { key: 'calendar', label: 'Business Calendar' },
]

const calendarForm = ref({
  date: new Date().toISOString().slice(0, 10),
  is_closed: false,
  is_holiday: false,
  is_festival: false,
  note: '',
})

const channelOptions = [
  { label: 'In-Store', value: 'in-store' },
  { label: 'Online', value: 'online' },
  { label: 'Phone', value: 'phone' },
  { label: 'Wholesale', value: 'wholesale' },
]

const kpiItems = computed(() => {
  const s = summary.value
  const totalOrders = s?.total_orders ?? 0
  const rev = s?.total_revenue ?? 0
  const items = [
    { label: 'Total Orders', value: totalOrders.toLocaleString('en-US'), sub: `${s?.total_line_items ?? 0} line items` },
    { label: 'Total Revenue', value: `$${Number(rev).toLocaleString('en-US', { maximumFractionDigits: 0 })}`, sub: totalOrders ? `Avg. $${(rev / totalOrders).toFixed(2)} / order` : 'No orders yet' },
  ]
  if (!authStore.isEmployee && s?.total_profit != null) {
    items.push({
      label: 'Total Profit',
      value: `$${Number(s.total_profit).toLocaleString('en-US', { maximumFractionDigits: 0 })}`,
      tone: 'pos',
      sub: 'Net of unit cost',
    })
  } else {
    items.push({
      label: 'Date Span',
      value: s?.date_range ? `${s.date_range.start}` : '—',
      sub: s?.date_range ? `Through ${s.date_range.end}` : 'No range',
    })
  }
  items.push({
    label: 'Unique Customers',
    value: String(s?.unique_customers ?? 0),
    sub: 'Identified buyers',
  })
  return items
})

const productOptions = computed(() =>
  products.value.map((p) => ({ label: `${p.product_name} (${p.product_id})`, value: p.product_id }))
)

const orderForm = ref({
  customer_name: '',
  customer_email: '',
  order_time: Date.now(),
  channel: null,
  is_promotion: false,
  line_items: [{ product_id: null, quantity: 1, unit_price: null, unit_cost: null, inventory_level: null }],
})

const orderTotal = computed(() =>
  orderForm.value.line_items.reduce((sum, i) => sum + (i.quantity || 0) * (i.unit_price || 0), 0)
)

const orderProfit = computed(() =>
  orderForm.value.line_items.reduce((sum, i) => {
    const p = products.value.find((pr) => pr.product_id === i.product_id)
    const cost = i.unit_cost ?? p?.cost ?? 0
    return sum + (i.quantity || 0) * ((i.unit_price || 0) - cost)
  }, 0)
)

const orderColumns = computed(() => {
  const cols = [
    { title: 'Timestamp', key: 'order_time', width: 170, render: (r) => h('span', { class: 'pi-mono', style: 'font-size:12px' }, new Date(r.order_time).toLocaleString()) },
    { title: 'Customer', key: 'customer_name', render: (r) => r.customer_name || 'Guest' },
    { title: 'Items', key: 'items', render: (r) => `${r.items?.length || 0} item(s)` },
    { title: 'Revenue', key: 'total_revenue', render: (r) => h('strong', { class: 'pi-mono' }, `$${(r.total_revenue ?? 0).toFixed(2)}`) },
  ]
  if (!authStore.isEmployee) {
    cols.push({
      title: 'Profit',
      key: 'total_profit',
      render: (r) => h('span', { class: 'pi-mono' }, r.total_profit != null ? `$${r.total_profit.toFixed(2)}` : '—'),
    })
  }
  cols.push({ title: 'Channel', key: 'channel', render: (r) => r.channel || '—' })
  cols.push({
    title: '',
    key: 'actions',
    align: 'right',
    render: (r) => h('div', { style: 'display:flex;justify-content:flex-end;gap:6px' }, [
      h(NButton, { size: 'tiny', onClick: () => { selectedOrder.value = r; showDetail.value = true } }, { default: () => 'Details' }),
      authStore.canManage
        ? h(NPopconfirm, { onPositiveClick: () => deleteOrder(r.order_id) }, {
            default: () => 'Delete this order?',
            trigger: () => h(NButton, { size: 'tiny', quaternary: true, type: 'error' }, { default: () => 'Delete' }),
          })
        : null,
    ]),
  })
  return cols
})

const productColumns = computed(() => {
  const cols = [
    { title: 'SKU', key: 'product_id', render: (r) => h('span', { class: 'pi-sku-pill' }, r.product_id) },
    { title: 'Units Sold', key: 'total_quantity', render: (r) => h('span', { class: 'pi-tabular' }, r.total_quantity) },
    { title: 'Revenue', key: 'total_revenue', render: (r) => h('strong', { class: 'pi-mono' }, `$${(r.total_revenue ?? 0).toFixed(2)}`) },
  ]
  if (!authStore.isEmployee) {
    cols.push({
      title: 'Profit',
      key: 'total_profit',
      render: (r) => h('span', { class: 'pi-mono' }, r.total_profit != null ? `$${r.total_profit.toFixed(2)}` : '—'),
    })
  }
  cols.push({ title: 'Avg. Price', key: 'avg_price', render: (r) => h('span', { class: 'pi-mono' }, `$${(r.avg_price ?? 0).toFixed(2)}`) })
  cols.push({ title: 'Orders', key: 'orders' })
  return cols
})

const customerColumns = [
  { title: 'Customer', key: 'customer_name', render: (r) => r.customer_name || '—' },
  { title: 'Email', key: 'customer_email' },
  { title: 'Orders', key: 'total_orders' },
  { title: 'Total Spent', key: 'total_spent', render: (r) => h('strong', { class: 'pi-mono' }, `$${(r.total_spent ?? 0).toFixed(2)}`) },
  { title: 'First Order', key: 'first_order', render: (r) => h('span', { class: 'pi-mono' }, r.first_order) },
  { title: 'Last Order', key: 'last_order', render: (r) => h('span', { class: 'pi-mono' }, r.last_order) },
]

const calendarColumns = computed(() => {
  const cols = [
    { title: 'Date', key: 'date', render: (r) => h('span', { class: 'pi-mono' }, r.date) },
    {
      title: 'Type',
      key: 'flags',
      render: (r) => h('div', { style: 'display:flex;gap:6px' }, [
        r.is_closed ? h(NTag, { type: 'error', size: 'small' }, { default: () => 'Closed' }) : null,
        r.is_holiday ? h(NTag, { type: 'warning', size: 'small' }, { default: () => 'Holiday' }) : null,
        r.is_festival ? h(NTag, { type: 'info', size: 'small' }, { default: () => 'Festival' }) : null,
      ]),
    },
    { title: 'Note', key: 'note', render: (r) => r.note || '—' },
  ]
  if (authStore.canManage) {
    cols.push({
      title: '',
      key: 'del',
      align: 'right',
      render: (r) => h(NButton, { size: 'tiny', quaternary: true, type: 'error', onClick: () => deleteCalendar(r.id) }, { default: () => 'Remove' }),
    })
  }
  return cols
})

function addItem() {
  orderForm.value.line_items.push({ product_id: null, quantity: 1, unit_price: null, unit_cost: null, inventory_level: null })
}

function removeItem(i) {
  orderForm.value.line_items.splice(i, 1)
}

function autoFillPrice(productId, index) {
  const product = products.value.find((p) => p.product_id === productId)
  if (product) {
    orderForm.value.line_items[index].unit_price = product.base_price
    orderForm.value.line_items[index].unit_cost = product.cost
  }
}

async function submitOrder() {
  orderError.value = null
  const validItems = orderForm.value.line_items.filter((i) => i.product_id && i.unit_price != null)
  if (!validItems.length) {
    orderError.value = 'Add at least one item with product and price'
    return
  }
  submitting.value = true
  try {
    await ordersStore.createOrder({
      customer_name: orderForm.value.customer_name || null,
      customer_email: orderForm.value.customer_email || null,
      order_time: new Date(orderForm.value.order_time).toISOString(),
      channel: orderForm.value.channel,
      is_promotion: orderForm.value.is_promotion,
      line_items: validItems,
    })
    orders.value = await ordersStore.fetchOrders()
    summary.value = await ordersStore.fetchSummary()
    showOrderForm.value = false
    orderForm.value = {
      customer_name: '',
      customer_email: '',
      order_time: Date.now(),
      channel: null,
      is_promotion: false,
      line_items: [{ product_id: null, quantity: 1, unit_price: null, unit_cost: null, inventory_level: null }],
    }
  } catch (err) {
    orderError.value = err.response?.data?.detail || 'Failed to create order'
  } finally {
    submitting.value = false
  }
}

async function deleteOrder(orderId) {
  await ordersStore.deleteOrder(orderId)
  orders.value = orders.value.filter((o) => o.order_id !== orderId)
  summary.value = await ordersStore.fetchSummary()
}

async function handleImport(data) {
  const file = data.file.file
  importError.value = null
  importResult.value = null
  try {
    importResult.value = await ordersStore.importCSV(file)
    orders.value = await ordersStore.fetchOrders()
    summary.value = await ordersStore.fetchSummary()
  } catch (err) {
    importError.value = err.response?.data?.detail || 'Import failed'
  }
}

async function fetchAggregated() {
  const res = await api.get(`/orders/aggregated?granularity=${granularity.value}`)
  aggregated.value = res.data
  await nextTick()
  drawChart()
}

function drawChart() {
  if (!chartCanvas.value || !aggregated.value.length) return
  import('chart.js').then(({ Chart, registerables }) => {
    Chart.register(...registerables)
    const existing = Chart.getChart(chartCanvas.value)
    if (existing) existing.destroy()

    const datasets = [
      {
        label: 'Revenue ($)',
        data: aggregated.value.map((d) => d.revenue),
        backgroundColor: 'rgba(13, 110, 82, 0.78)',
        borderRadius: 4,
      },
    ]
    if (!authStore.isEmployee && aggregated.value.some((d) => d.profit != null)) {
      datasets.push({
        label: 'Profit ($)',
        data: aggregated.value.map((d) => d.profit),
        backgroundColor: 'rgba(104, 115, 110, 0.55)',
        borderRadius: 4,
      })
    }

    chartInstance = new Chart(chartCanvas.value, {
      type: 'bar',
      data: {
        labels: aggregated.value.map((d) => d.period),
        datasets,
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        plugins: {
          legend: { position: 'top', align: 'end', labels: { boxWidth: 10, usePointStyle: true } },
        },
        scales: {
          x: { grid: { display: false } },
          y: { beginAtZero: true, border: { display: false }, grid: { color: 'rgba(12, 17, 15, 0.05)' } },
        },
      },
    })
  })
}

async function fetchCalendar() {
  const res = await api.get('/orders/calendar')
  calendarEntries.value = res.data
}

async function saveCalendar() {
  await api.post('/orders/calendar', calendarForm.value)
  calendarForm.value.note = ''
  await fetchCalendar()
}

async function deleteCalendar(id) {
  await api.delete(`/orders/calendar/${id}`)
  await fetchCalendar()
}

watch(activeTab, async (tab) => {
  if (tab === 'analytics') await fetchAggregated()
  if (tab === 'products') {
    const res = await api.get('/orders/by-product')
    byProduct.value = res.data
  }
  if (tab === 'customers') {
    const res = await api.get('/orders/customers')
    customers.value = res.data
  }
  if (tab === 'calendar') await fetchCalendar()
})

onMounted(async () => {
  orders.value = await ordersStore.fetchOrders()
  summary.value = await ordersStore.fetchSummary()
  products.value = await productsStore.fetchProducts()
})

onBeforeUnmount(() => {
  if (chartInstance) {
    chartInstance.destroy()
    chartInstance = null
  }
})
</script>

<style scoped>
.tabs-bar {
  display: flex;
  gap: 4px;
  padding: 10px 14px;
  border-bottom: 1px solid var(--hairline);
  overflow-x: auto;
}

.tab-btn {
  height: 32px;
  padding: 0 12px;
  border-radius: 7px;
  border: 1px solid transparent;
  background: transparent;
  color: var(--ink-2);
  font-size: 12.5px;
  font-weight: 550;
  cursor: pointer;
  white-space: nowrap;
  transition: background 0.12s, color 0.12s;
}

.tab-btn:hover {
  background: var(--bg-subtle);
  color: var(--ink);
}

.tab-btn.active {
  background: var(--bg-subtle);
  border-color: var(--hairline);
  color: var(--ink);
  font-weight: 650;
}

.line-item-row {
  display: flex;
  gap: 8px;
  align-items: center;
  margin-bottom: 10px;
}

.order-totals {
  margin-top: 16px;
  text-align: right;
  font-size: 13.5px;
  color: var(--ink-2);
}

.order-totals strong {
  color: var(--ink);
  font-size: 15px;
}

.calendar-form {
  display: flex;
  gap: 12px;
  align-items: center;
  flex-wrap: wrap;
  margin-bottom: 18px;
}
</style>
