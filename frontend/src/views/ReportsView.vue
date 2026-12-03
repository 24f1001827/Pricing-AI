<template>
  <div class="page">
    <AppNav />
    <div class="content">
      <div class="page-header">
        <div>
          <p class="section-kicker">Automated Reporting</p>
          <h1>Scheduled Reports</h1>
          <p class="subtitle">Preview performance summaries, export PDFs, and schedule automated email briefings</p>
        </div>
        <div style="display: flex; gap: 10px; flex-wrap: wrap">
          <n-button @click="loadAll">Refresh</n-button>
          <n-button @click="downloadPdf" :loading="downloadingPdf">Download PDF</n-button>
          <n-button v-if="authStore.canManage" @click="openSendNowModal">Send Now</n-button>
          <n-button v-if="authStore.canManage" type="primary" @click="openCreateModal">New Schedule</n-button>
        </div>
      </div>

      <n-alert v-if="notice" type="success" closable @close="notice = null" style="margin-bottom: 16px">
        {{ notice }}
      </n-alert>
      <n-alert v-if="error" type="error" closable @close="error = null" style="margin-bottom: 16px">
        {{ error }}
      </n-alert>

      <!-- Live Report Preview -->
      <div class="panel" style="margin-bottom: 24px">
        <div class="panel-header">
          <div>
            <h2>Report Preview</h2>
            <p class="panel-sub">Select a date range to inspect metrics before sending</p>
          </div>
          <div style="display: flex; gap: 8px; align-items: center; flex-wrap: wrap">
            <n-input v-model:value="previewStart" placeholder="YYYY-MM-DD" style="width: 140px" size="small" />
            <span style="color: var(--text-muted)">to</span>
            <n-input v-model:value="previewEnd" placeholder="YYYY-MM-DD" style="width: 140px" size="small" />
            <n-button size="small" type="primary" :loading="reportsStore.previewLoading" @click="loadPreview">
              Load Preview
            </n-button>
          </div>
        </div>

        <n-spin :show="reportsStore.previewLoading">
          <div v-if="preview">
            <n-alert v-if="preview.stale_data_banner" type="warning" style="margin-bottom: 16px">
              {{ preview.stale_data_banner }}
            </n-alert>

            <div v-if="!preview.has_data" class="empty-inline">
              No order data found in this workspace yet. Upload orders to populate reports.
            </div>

            <template v-else>
              <div v-if="preview.kpis" class="stats-grid" style="margin-bottom: 18px">
                <div class="stat-card">
                  <p class="stat-label">Revenue</p>
                  <p class="stat-value">₹{{ formatNum(preview.kpis.revenue) }}</p>
                  <p v-if="preview.kpi_deltas?.revenue_arrow" class="stat-delta" :class="deltaClass(preview.kpi_deltas.revenue_pct)">
                    {{ preview.kpi_deltas.revenue_arrow }} vs prior
                  </p>
                </div>
                <div v-if="preview.kpis.profit !== null && preview.kpis.profit !== undefined" class="stat-card">
                  <p class="stat-label">Profit</p>
                  <p class="stat-value">₹{{ formatNum(preview.kpis.profit) }}</p>
                  <p v-if="preview.kpi_deltas?.profit_arrow" class="stat-delta" :class="deltaClass(preview.kpi_deltas.profit_pct)">
                    {{ preview.kpi_deltas.profit_arrow }} vs prior
                  </p>
                </div>
                <div class="stat-card">
                  <p class="stat-label">Orders</p>
                  <p class="stat-value">{{ formatNum(preview.kpis.orders) }}</p>
                  <p v-if="preview.kpi_deltas?.orders_arrow" class="stat-delta" :class="deltaClass(preview.kpi_deltas.orders_pct)">
                    {{ preview.kpi_deltas.orders_arrow }} vs prior
                  </p>
                </div>
                <div class="stat-card">
                  <p class="stat-label">Units Sold</p>
                  <p class="stat-value">{{ formatNum(preview.kpis.units) }}</p>
                </div>
              </div>

              <div v-if="preview.insights?.length" class="insights-box" style="margin-bottom: 18px">
                <strong>Key Insights</strong>
                <ul>
                  <li v-for="(ins, idx) in preview.insights" :key="idx">{{ ins }}</li>
                </ul>
              </div>

              <div class="preview-two-col">
                <div v-if="preview.top_products?.length">
                  <h3 class="sub-heading">Top Products</h3>
                  <table class="mini-table">
                    <thead>
                      <tr>
                        <th>Product</th>
                        <th style="text-align: right">Revenue</th>
                        <th style="text-align: right">Units</th>
                      </tr>
                    </thead>
                    <tbody>
                      <tr v-for="p in preview.top_products" :key="p.product_id">
                        <td>{{ p.product_name || p.product_id }}</td>
                        <td style="text-align: right">₹{{ formatNum(p.revenue) }}</td>
                        <td style="text-align: right">{{ formatNum(p.units) }}</td>
                      </tr>
                    </tbody>
                  </table>
                </div>

                <div v-if="preview.inventory_alerts?.length">
                  <h3 class="sub-heading">Needs Attention ({{ preview.inventory_alerts.length }})</h3>
                  <div class="alert-list">
                    <div
                      v-for="a in preview.inventory_alerts.slice(0, 5)"
                      :key="a.id"
                      class="alert-pill"
                      :class="a.severity"
                    >
                      <span class="alert-pill-title">{{ a.title }}</span>
                      <span class="alert-pill-msg">{{ a.message }}</span>
                    </div>
                  </div>
                </div>
              </div>
            </template>
          </div>
        </n-spin>
      </div>

      <!-- Report Schedules -->
      <div v-if="authStore.canManage" class="panel" style="margin-bottom: 24px">
        <div class="panel-header">
          <div>
            <h2>Configured Schedules</h2>
            <p class="panel-sub">Polled every 15 minutes in your configured timezone</p>
          </div>
        </div>

        <n-spin :show="reportsStore.loading">
          <div v-if="!schedules.length" class="empty-inline">
            No scheduled reports configured yet. Click "New Schedule" to automate email briefings.
          </div>
          <div v-else class="schedule-list">
            <div v-for="s in schedules" :key="s.id" class="schedule-card">
              <div class="schedule-main">
                <div style="display: flex; align-items: center; gap: 8px; flex-wrap: wrap">
                  <strong style="font-size: 15px">{{ s.name }}</strong>
                  <n-tag type="info" size="small">{{ s.frequency.toUpperCase() }}</n-tag>
                  <n-tag :type="s.is_active ? 'success' : 'default'" size="small">
                    {{ s.is_active ? 'ACTIVE' : 'PAUSED' }}
                  </n-tag>
                  <n-tag v-if="s.attach_pdf" size="small">PDF Attached</n-tag>
                </div>
                <p class="schedule-meta">
                  Send at {{ s.send_time }} ({{ s.timezone }}) • Recipients: {{ s.recipients.join(', ') }}
                  <span v-if="s.last_run_at"> • Last sent: {{ formatDate(s.last_run_at) }}</span>
                </p>
              </div>
              <div class="schedule-actions">
                <n-button size="small" @click="sendScheduleNow(s)" :loading="reportsStore.sending">Send Now</n-button>
                <n-button size="small" @click="openEditModal(s)">Edit</n-button>
                <n-button size="small" type="error" ghost @click="handleDelete(s.id)">Delete</n-button>
              </div>
            </div>
          </div>
        </n-spin>
      </div>

      <!-- Run History -->
      <div class="panel">
        <div class="panel-header">
          <div>
            <h2>Delivery History</h2>
            <p class="panel-sub">Recent sent and failed report deliveries</p>
          </div>
        </div>
        <div v-if="!runs.length" class="empty-inline">No report runs recorded yet.</div>
        <table v-else class="mini-table">
          <thead>
            <tr>
              <th>Sent At</th>
              <th>Period</th>
              <th>Trigger</th>
              <th>Recipients</th>
              <th>Status</th>
              <th>Error / Action</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="r in runs" :key="r.id">
              <td>{{ formatDate(r.created_at) }}</td>
              <td>{{ r.period_start }} → {{ r.period_end }}</td>
              <td>{{ r.trigger }}</td>
              <td>{{ r.recipients.join(', ') }}</td>
              <td>
                <n-tag :type="r.status === 'sent' ? 'success' : 'error'" size="small">
                  {{ r.status.toUpperCase() }}
                </n-tag>
              </td>
              <td>
                <div style="display: flex; align-items: center; gap: 8px">
                  <n-button text size="tiny" type="primary" @click="reportsStore.downloadRunPdf(r.id, r.period_end)">
                    PDF
                  </n-button>
                  <span v-if="r.error" class="err-text">{{ r.error }}</span>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Create / Edit Schedule Modal -->
    <n-modal v-model:show="showScheduleModal" preset="card" :title="editingId ? 'Edit Report Schedule' : 'New Report Schedule'" style="width: 560px">
      <div class="modal-form">
        <label>Schedule Name</label>
        <n-input v-model:value="form.name" placeholder="e.g. Weekly Executive Briefing" />

        <div class="two-col">
          <div>
            <label>Frequency</label>
            <n-select v-model:value="form.frequency" :options="frequencyOptions" />
          </div>
          <div>
            <label>Send Time (HH:MM)</label>
            <n-input v-model:value="form.send_time" placeholder="09:00" />
          </div>
        </div>

        <div class="two-col" v-if="form.frequency !== 'daily'">
          <div v-if="form.frequency === 'weekly'">
            <label>Day of Week</label>
            <n-select v-model:value="form.day_of_week" :options="weekdayOptions" />
          </div>
          <div v-if="form.frequency === 'monthly'">
            <label>Day of Month (1–28)</label>
            <n-input-number v-model:value="form.day_of_month" :min="1" :max="28" style="width: 100%" />
          </div>
          <div>
            <label>Timezone</label>
            <n-input v-model:value="form.timezone" placeholder="Asia/Kolkata" />
          </div>
        </div>

        <label>Recipients (comma-separated emails)</label>
        <n-input v-model:value="form.recipientsText" placeholder="team@company.com, ceo@company.com" />

        <label>Sections Included</label>
        <n-checkbox-group v-model:value="form.sections">
          <div style="display: flex; flex-wrap: wrap; gap: 10px">
            <n-checkbox v-for="sec in sectionOptions" :key="sec.value" :value="sec.value" :label="sec.label" />
          </div>
        </n-checkbox-group>

        <div style="display: flex; gap: 20px; margin-top: 6px">
          <n-checkbox v-model:checked="form.attach_pdf">Attach PDF report</n-checkbox>
          <n-checkbox v-model:checked="form.is_active">Schedule active</n-checkbox>
        </div>

        <div style="display: flex; justify-content: flex-end; gap: 10px; margin-top: 12px">
          <n-button @click="showScheduleModal = false">Cancel</n-button>
          <n-button type="primary" :loading="saving" @click="saveSchedule">Save Schedule</n-button>
        </div>
      </div>
    </n-modal>

    <!-- Ad-hoc Send Now Modal -->
    <n-modal v-model:show="showSendModal" preset="card" title="Send Report Now" style="width: 460px">
      <div class="modal-form">
        <label>Recipients (comma-separated)</label>
        <n-input v-model:value="sendForm.recipientsText" placeholder="you@company.com" />
        <div class="two-col">
          <div>
            <label>Period Start</label>
            <n-input v-model:value="sendForm.period_start" placeholder="YYYY-MM-DD" />
          </div>
          <div>
            <label>Period End</label>
            <n-input v-model:value="sendForm.period_end" placeholder="YYYY-MM-DD" />
          </div>
        </div>
        <n-checkbox v-model:checked="sendForm.attach_pdf">Attach PDF report</n-checkbox>
        <div style="display: flex; justify-content: flex-end; gap: 10px; margin-top: 12px">
          <n-button @click="showSendModal = false">Cancel</n-button>
          <n-button type="primary" :loading="reportsStore.sending" @click="submitSendNow">Send Report</n-button>
        </div>
      </div>
    </n-modal>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import AppNav from '@/components/AppNav.vue'
import { useAuthStore } from '@/stores/auth'
import { useReportsStore } from '@/stores/reports'
import {
  NAlert,
  NButton,
  NCheckbox,
  NCheckboxGroup,
  NInput,
  NInputNumber,
  NModal,
  NSelect,
  NSpin,
  NTag,
} from 'naive-ui'

const authStore = useAuthStore()
const reportsStore = useReportsStore()

const notice = ref(null)
const error = ref(null)
const saving = ref(false)
const downloadingPdf = ref(false)
const showScheduleModal = ref(false)
const showSendModal = ref(false)
const editingId = ref(null)

const today = new Date()
const weekAgo = new Date(today.getTime() - 7 * 86400000)
const yesterday = new Date(today.getTime() - 86400000)
const fmtIso = (d) => d.toISOString().slice(0, 10)

const previewStart = ref(fmtIso(weekAgo))
const previewEnd = ref(fmtIso(yesterday))

const schedules = computed(() => reportsStore.schedules)
const runs = computed(() => reportsStore.runs)
const preview = computed(() => reportsStore.preview)

const frequencyOptions = [
  { label: 'Daily', value: 'daily' },
  { label: 'Weekly', value: 'weekly' },
  { label: 'Monthly', value: 'monthly' },
]

const weekdayOptions = [
  { label: 'Monday', value: 0 },
  { label: 'Tuesday', value: 1 },
  { label: 'Wednesday', value: 2 },
  { label: 'Thursday', value: 3 },
  { label: 'Friday', value: 4 },
  { label: 'Saturday', value: 5 },
  { label: 'Sunday', value: 6 },
]

const sectionOptions = [
  { label: 'KPIs & Deltas', value: 'kpis' },
  { label: 'Daily Trend', value: 'trend' },
  { label: 'Top / Bottom Products', value: 'top_products' },
  { label: 'Inventory Alerts', value: 'inventory' },
  { label: 'A/B Tests', value: 'ab_tests' },
  { label: 'Anomalies', value: 'anomalies' },
]

const form = ref({
  name: 'Weekly Pricing Summary',
  frequency: 'weekly',
  day_of_week: 0,
  day_of_month: 1,
  send_time: '09:00',
  timezone: 'Asia/Kolkata',
  recipientsText: '',
  sections: ['kpis', 'trend', 'top_products', 'inventory', 'ab_tests', 'anomalies'],
  attach_pdf: true,
  is_active: true,
})

const sendForm = ref({
  recipientsText: '',
  period_start: previewStart.value,
  period_end: previewEnd.value,
  attach_pdf: true,
})

function formatNum(v) {
  return Number(v || 0).toLocaleString('en-IN', { maximumFractionDigits: 0 })
}

function formatDate(iso) {
  if (!iso) return '–'
  return new Date(iso).toLocaleString()
}

function deltaClass(pct) {
  if (pct === null || pct === undefined) return ''
  return pct >= 0 ? 'pos' : 'neg'
}

async function loadPreview() {
  error.value = null
  try {
    await reportsStore.fetchPreview(previewStart.value, previewEnd.value)
  } catch (e) {
    error.value = e?.response?.data?.detail || 'Failed to load report preview'
  }
}

async function loadAll() {
  error.value = null
  try {
    const tasks = [reportsStore.fetchRuns(), loadPreview()]
    if (authStore.canManage) tasks.push(reportsStore.fetchSchedules())
    await Promise.all(tasks)
  } catch (e) {
    error.value = e?.response?.data?.detail || 'Failed to load reports'
  }
}

async function downloadPdf() {
  downloadingPdf.value = true
  try {
    await reportsStore.downloadPreviewPdf(previewStart.value, previewEnd.value)
  } catch (e) {
    error.value = e?.response?.data?.detail || 'Failed to download PDF'
  } finally {
    downloadingPdf.value = false
  }
}

function openCreateModal() {
  editingId.value = null
  form.value = {
    name: 'Weekly Pricing Summary',
    frequency: 'weekly',
    day_of_week: 0,
    day_of_month: 1,
    send_time: '09:00',
    timezone: 'Asia/Kolkata',
    recipientsText: authStore.user?.email || '',
    sections: ['kpis', 'trend', 'top_products', 'inventory', 'ab_tests', 'anomalies'],
    attach_pdf: true,
    is_active: true,
  }
  showScheduleModal.value = true
}

function openEditModal(s) {
  editingId.value = s.id
  form.value = {
    name: s.name,
    frequency: s.frequency,
    day_of_week: s.day_of_week ?? 0,
    day_of_month: s.day_of_month ?? 1,
    send_time: s.send_time || '09:00',
    timezone: s.timezone || 'Asia/Kolkata',
    recipientsText: (s.recipients || []).join(', '),
    sections: s.sections || ['kpis', 'trend', 'top_products', 'inventory', 'ab_tests', 'anomalies'],
    attach_pdf: s.attach_pdf,
    is_active: s.is_active,
  }
  showScheduleModal.value = true
}

async function saveSchedule() {
  saving.value = true
  error.value = null
  try {
    const payload = {
      name: form.value.name,
      frequency: form.value.frequency,
      day_of_week: form.value.day_of_week,
      day_of_month: form.value.day_of_month,
      send_time: form.value.send_time,
      timezone: form.value.timezone,
      recipients: form.value.recipientsText.split(',').map((s) => s.trim()).filter(Boolean),
      sections: form.value.sections,
      attach_pdf: form.value.attach_pdf,
      is_active: form.value.is_active,
    }
    if (editingId.value) {
      await reportsStore.updateSchedule(editingId.value, payload)
      notice.value = 'Schedule updated.'
    } else {
      await reportsStore.createSchedule(payload)
      notice.value = 'Schedule created.'
    }
    showScheduleModal.value = false
  } catch (e) {
    error.value = e?.response?.data?.detail || 'Failed to save schedule'
  } finally {
    saving.value = false
  }
}

async function handleDelete(id) {
  error.value = null
  try {
    await reportsStore.deleteSchedule(id)
    notice.value = 'Schedule deleted.'
  } catch (e) {
    error.value = e?.response?.data?.detail || 'Failed to delete schedule'
  }
}

async function sendScheduleNow(s) {
  error.value = null
  try {
    const run = await reportsStore.sendNow({ schedule_id: s.id })
    if (run.status === 'sent') {
      notice.value = `Report sent to ${run.recipients.join(', ')}.`
    } else {
      error.value = `Delivery failed: ${run.error || 'Unknown SMTP error'}`
    }
  } catch (e) {
    error.value = e?.response?.data?.detail || 'Failed to send report'
  }
}

function openSendNowModal() {
  sendForm.value = {
    recipientsText: authStore.user?.email || '',
    period_start: previewStart.value,
    period_end: previewEnd.value,
    attach_pdf: true,
  }
  showSendModal.value = true
}

async function submitSendNow() {
  error.value = null
  try {
    const recipients = sendForm.value.recipientsText.split(',').map((s) => s.trim()).filter(Boolean)
    const run = await reportsStore.sendNow({
      recipients,
      period_start: sendForm.value.period_start,
      period_end: sendForm.value.period_end,
      attach_pdf: sendForm.value.attach_pdf,
    })
    showSendModal.value = false
    if (run.status === 'sent') {
      notice.value = `Report sent to ${run.recipients.join(', ')}.`
    } else {
      error.value = `Report run recorded as failed: ${run.error || 'SMTP not configured'}`
    }
  } catch (e) {
    error.value = e?.response?.data?.detail || 'Failed to send report'
  }
}

onMounted(loadAll)
</script>

<style scoped>
.page { min-height: 100vh; background: var(--bg); }
.content { max-width: 1200px; margin: 0 auto; padding: 32px 24px 64px; }
.page-header { display: flex; justify-content: space-between; align-items: flex-end; gap: 16px; margin-bottom: 24px; flex-wrap: wrap; }
.section-kicker { font-size: 11px; font-weight: 750; letter-spacing: .08em; text-transform: uppercase; color: var(--primary); margin: 0 0 4px; }
h1 { font-size: 28px; font-weight: 800; margin: 0 0 6px; color: var(--text-primary); }
.subtitle { color: var(--text-secondary); margin: 0; font-size: 14px; }

.panel { background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius-md); padding: 20px 24px; }
.panel-header { display: flex; justify-content: space-between; align-items: flex-start; gap: 16px; margin-bottom: 16px; flex-wrap: wrap; }
.panel-header h2 { font-size: 17px; font-weight: 750; margin: 0 0 2px; color: var(--text-primary); }
.panel-sub { font-size: 12px; color: var(--text-muted); margin: 0; }

.stats-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 14px; }
.stat-card { background: var(--surface-2); border: 1px solid var(--border); border-radius: 10px; padding: 14px 16px; }
.stat-label { font-size: 11px; font-weight: 700; text-transform: uppercase; color: var(--text-muted); margin: 0 0 6px; }
.stat-value { font-size: 22px; font-weight: 800; color: var(--text-primary); margin: 0; }
.stat-delta { font-size: 12px; font-weight: 650; margin: 4px 0 0; }
.stat-delta.pos { color: #16a34a; }
.stat-delta.neg { color: #dc2626; }

.insights-box { background: var(--primary-light); border-left: 4px solid var(--primary); border-radius: 6px; padding: 12px 16px; font-size: 13px; }
.insights-box ul { margin: 6px 0 0; padding-left: 18px; }

.preview-two-col { display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 20px; }
.sub-heading { font-size: 13px; font-weight: 750; text-transform: uppercase; letter-spacing: .04em; color: var(--text-secondary); margin: 0 0 8px; }

.mini-table { width: 100%; border-collapse: collapse; font-size: 13px; }
.mini-table th { text-align: left; font-size: 11px; text-transform: uppercase; color: var(--text-muted); padding: 8px 10px; border-bottom: 1px solid var(--border); }
.mini-table td { padding: 9px 10px; border-bottom: 1px solid var(--border); color: var(--text-primary); }

.alert-list { display: flex; flex-direction: column; gap: 8px; }
.alert-pill { padding: 8px 12px; border-radius: 8px; border: 1px solid var(--border); background: var(--surface-2); display: flex; flex-direction: column; gap: 2px; font-size: 12px; }
.alert-pill.critical { border-color: #fecaca; background: #fef2f2; }
.alert-pill-title { font-weight: 700; color: var(--text-primary); }
.alert-pill-msg { color: var(--text-secondary); }

.schedule-list { display: flex; flex-direction: column; gap: 12px; }
.schedule-card { display: flex; justify-content: space-between; align-items: center; gap: 16px; padding: 14px 16px; border: 1px solid var(--border); border-radius: 10px; background: var(--surface-2); flex-wrap: wrap; }
.schedule-meta { margin: 6px 0 0; font-size: 12px; color: var(--text-secondary); }
.schedule-actions { display: flex; gap: 8px; }

.empty-inline { padding: 20px; text-align: center; color: var(--text-muted); font-size: 13px; }
.err-text { font-size: 12px; color: #dc2626; max-width: 260px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }

.modal-form { display: flex; flex-direction: column; gap: 10px; }
.modal-form label { font-size: 12px; font-weight: 700; color: var(--text-secondary); }
.two-col { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
</style>
