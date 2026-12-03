<template>
  <AppShell
    section="Team Access"
    title="Team &amp; Permissions"
    subtitle="Invite staff to manage stock and orders while keeping unit costs, profit margins, and price changes owner-only."
  >
    <template #actions>
      <n-button @click="fetchEmployees" :loading="loading">Refresh</n-button>
      <n-button type="primary" @click="openModal">+ Add Staff Member</n-button>
    </template>

    <div v-if="notice" class="pi-banner info">
      <span>{{ notice }}</span>
      <n-button text size="tiny" @click="notice = null">Dismiss</n-button>
    </div>
    <div v-if="error" class="pi-banner danger">
      <span>{{ error }}</span>
      <n-button text size="tiny" @click="error = null">Dismiss</n-button>
    </div>

    <div class="team-stage">
      <!-- Left: Staff Directory -->
      <section class="pi-surface">
        <div class="table-head">
          <h2 class="pi-section-title">Workspace Staff ({{ employees.length }})</h2>
          <p class="pi-section-sub">Accounts sharing access to your catalog, orders, and inventory</p>
        </div>

        <n-spin :show="loading">
          <div v-if="!employees.length" class="empty-team">
            <p class="empty-title">No staff members added yet</p>
            <p class="empty-sub">Create a staff login for warehouse or store employees who handle restocking and order entry.</p>
            <n-button size="small" type="primary" style="margin-top: 12px" @click="openModal">+ Add Staff Member</n-button>
          </div>
          <table v-else class="clean-table">
            <thead>
              <tr>
                <th>Name</th>
                <th>Email</th>
                <th>Role</th>
                <th style="text-align: right">Action</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="emp in employees" :key="emp.id">
                <td><strong>{{ emp.name }}</strong></td>
                <td>{{ emp.email }}</td>
                <td><span class="role-badge">Staff</span></td>
                <td style="text-align: right">
                  <n-button size="tiny" type="error" quaternary @click="removeEmployee(emp)">Remove</n-button>
                </td>
              </tr>
            </tbody>
          </table>
        </n-spin>
      </section>

      <!-- Right: Role Capabilities Reference -->
      <aside class="pi-surface-pad">
        <h2 class="pi-section-title" style="margin-bottom: 4px">Staff Access Summary</h2>
        <p class="pi-section-sub" style="margin-bottom: 14px">Enforced automatically across screens, exports, and AI Advisor</p>

        <div class="perm-list">
          <div class="perm-item allowed">
            <span class="perm-mark">✓</span>
            <div>
              <strong>Inventory &amp; Restocking</strong>
              <span>View stock alerts and log incoming shipments</span>
            </div>
          </div>
          <div class="perm-item allowed">
            <span class="perm-mark">✓</span>
            <div>
              <strong>Order Entry &amp; CSV Import</strong>
              <span>Record sales and view revenue summaries</span>
            </div>
          </div>
          <div class="perm-item allowed">
            <span class="perm-mark">✓</span>
            <div>
              <strong>Scoped AI Advisor</strong>
              <span>Ask questions about demand, revenue, and stock</span>
            </div>
          </div>
          <div class="perm-item blocked">
            <span class="perm-mark">✕</span>
            <div>
              <strong>Unit Costs &amp; Profit Hidden</strong>
              <span>Margins and profit totals are stripped everywhere</span>
            </div>
          </div>
          <div class="perm-item blocked">
            <span class="perm-mark">✕</span>
            <div>
              <strong>No Price or Experiment Changes</strong>
              <span>Cannot apply prices, run A/B tests, or edit catalog</span>
            </div>
          </div>
        </div>
      </aside>
    </div>

    <n-modal v-model:show="showModal" preset="card" title="Add Staff Member" style="width: 440px">
      <div class="modal-form">
        <label>Full Name</label>
        <n-input v-model:value="form.name" placeholder="e.g. Priya Sharma" />
        <label>Work Email</label>
        <n-input v-model:value="form.email" placeholder="priya@company.com" />
        <label>Temporary Password (min. 8 characters)</label>
        <n-input v-model:value="form.password" type="password" show-password-on="click" placeholder="••••••••" />
        <div style="display: flex; justify-content: flex-end; gap: 10px; margin-top: 12px">
          <n-button @click="showModal = false">Cancel</n-button>
          <n-button type="primary" :loading="saving" @click="addEmployee">Create Account</n-button>
        </div>
      </div>
    </n-modal>
  </AppShell>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import AppShell from '@/components/AppShell.vue'
import api from '@/services/api'
import { NButton, NInput, NModal, NSpin } from 'naive-ui'

const employees = ref([])
const loading = ref(false)
const saving = ref(false)
const showModal = ref(false)
const notice = ref(null)
const error = ref(null)
const form = ref({ name: '', email: '', password: '' })

async function fetchEmployees() {
  loading.value = true
  error.value = null
  try {
    const res = await api.get('/team/employees')
    employees.value = res.data?.employees || []
  } catch (e) {
    error.value = e?.response?.data?.detail || 'Failed to load team members'
  } finally {
    loading.value = false
  }
}

function openModal() {
  form.value = { name: '', email: '', password: '' }
  showModal.value = true
}

async function addEmployee() {
  saving.value = true
  error.value = null
  try {
    await api.post('/team/employees', form.value)
    showModal.value = false
    notice.value = `Created staff account for ${form.value.email}.`
    await fetchEmployees()
  } catch (e) {
    error.value = e?.response?.data?.detail || 'Failed to add staff member'
  } finally {
    saving.value = false
  }
}

async function removeEmployee(emp) {
  error.value = null
  try {
    await api.delete(`/team/employees/${emp.id}`)
    notice.value = `Removed ${emp.email} from your workspace.`
    await fetchEmployees()
  } catch (e) {
    error.value = e?.response?.data?.detail || 'Failed to remove staff member'
  }
}

onMounted(fetchEmployees)
</script>

<style scoped>
.team-stage {
  display: grid;
  grid-template-columns: minmax(0, 1.35fr) minmax(300px, 0.85fr);
  gap: 20px;
  align-items: start;
}

.table-head {
  padding: 18px 20px 14px;
  border-bottom: 1px solid var(--hairline);
}

.clean-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
}

.clean-table th {
  text-align: left;
  font-size: 11px;
  font-weight: 650;
  text-transform: uppercase;
  letter-spacing: 0.05em;
  color: var(--ink-3);
  padding: 10px 20px;
  background: var(--bg-canvas);
  border-bottom: 1px solid var(--hairline);
}

.clean-table td {
  padding: 12px 20px;
  border-bottom: 1px solid var(--hairline);
}

.clean-table tr:last-child td {
  border-bottom: 0;
}

.role-badge {
  font-size: 11px;
  font-weight: 600;
  padding: 2px 8px;
  border-radius: 999px;
  background: var(--bg-subtle);
  color: var(--ink-2);
}

.empty-team {
  padding: 48px 24px;
  text-align: center;
}

.empty-title {
  font-weight: 650;
  color: var(--ink);
}

.empty-sub {
  font-size: 12.5px;
  color: var(--ink-3);
  max-width: 380px;
  margin: 4px auto 0;
}

.perm-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.perm-item {
  display: flex;
  gap: 10px;
  align-items: flex-start;
  font-size: 12.5px;
}

.perm-mark {
  width: 20px;
  height: 20px;
  border-radius: 5px;
  display: grid;
  place-items: center;
  font-size: 11px;
  font-weight: 700;
  flex-shrink: 0;
  margin-top: 1px;
}

.perm-item.allowed .perm-mark {
  background: var(--pos-soft);
  color: var(--pos);
}

.perm-item.blocked .perm-mark {
  background: var(--bg-subtle);
  color: var(--ink-3);
}

.perm-item strong {
  display: block;
  color: var(--ink);
  font-weight: 600;
}

.perm-item span {
  color: var(--ink-3);
  font-size: 12px;
}

.modal-form {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.modal-form label {
  font-size: 12px;
  font-weight: 600;
  color: var(--ink-2);
}

@media (max-width: 960px) {
  .team-stage {
    grid-template-columns: 1fr;
  }
}
</style>
