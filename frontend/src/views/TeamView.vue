<template>
  <div class="page">
    <AppNav />
    <div class="content">
      <div class="page-header">
        <div>
          <p class="section-kicker">Workspace Access Control</p>
          <h1>Team Settings</h1>
          <p class="subtitle">
            Add or remove employees in your workspace. Employees can manage inventory &amp; orders and use restricted AI Q&amp;A, without access to cost, profit, or pricing changes.
          </p>
        </div>
        <n-button type="primary" @click="openModal">+ Add Employee</n-button>
      </div>

      <n-alert v-if="notice" type="success" closable @close="notice = null" style="margin-bottom: 16px">
        {{ notice }}
      </n-alert>
      <n-alert v-if="error" type="error" closable @close="error = null" style="margin-bottom: 16px">
        {{ error }}
      </n-alert>

      <div class="panel">
        <div class="panel-header">
          <div>
            <h2>Workspace Employees</h2>
            <p class="panel-sub">{{ employees.length }} employee(s) with scoped workspace access</p>
          </div>
          <n-button size="small" @click="fetchEmployees" :loading="loading">Refresh</n-button>
        </div>

        <n-spin :show="loading">
          <div v-if="!employees.length" class="empty-inline">
            No employees added yet. Click "+ Add Employee" to invite a team member.
          </div>
          <table v-else class="mini-table">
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
                <td><n-tag size="small" type="info">{{ emp.role.toUpperCase() }}</n-tag></td>
                <td style="text-align: right">
                  <n-button size="tiny" type="error" ghost @click="removeEmployee(emp)">Remove</n-button>
                </td>
              </tr>
            </tbody>
          </table>
        </n-spin>
      </div>
    </div>

    <n-modal v-model:show="showModal" preset="card" title="Add Employee" style="width: 460px">
      <div class="modal-form">
        <label>Full Name</label>
        <n-input v-model:value="form.name" placeholder="e.g. Priya Sharma" />
        <label>Email</label>
        <n-input v-model:value="form.email" placeholder="priya@company.com" />
        <label>Initial Password (min 8 chars)</label>
        <n-input v-model:value="form.password" type="password" show-password-on="click" placeholder="••••••••" />
        <div style="display: flex; justify-content: flex-end; gap: 10px; margin-top: 12px">
          <n-button @click="showModal = false">Cancel</n-button>
          <n-button type="primary" :loading="saving" @click="addEmployee">Create Employee</n-button>
        </div>
      </div>
    </n-modal>
  </div>
</template>

<script setup>
import { onMounted, ref } from 'vue'
import AppNav from '@/components/AppNav.vue'
import api from '@/services/api'
import { NAlert, NButton, NInput, NModal, NSpin, NTag } from 'naive-ui'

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
    notice.value = `Added employee ${form.value.email}.`
    await fetchEmployees()
  } catch (e) {
    error.value = e?.response?.data?.detail || 'Failed to add employee'
  } finally {
    saving.value = false
  }
}

async function removeEmployee(emp) {
  error.value = null
  try {
    await api.delete(`/team/employees/${emp.id}`)
    notice.value = `Removed ${emp.email} from workspace.`
    await fetchEmployees()
  } catch (e) {
    error.value = e?.response?.data?.detail || 'Failed to remove employee'
  }
}

onMounted(fetchEmployees)
</script>

<style scoped>
.page { min-height: 100vh; background: var(--bg); }
.content { max-width: 960px; margin: 0 auto; padding: 32px 24px 64px; }
.page-header { display: flex; justify-content: space-between; align-items: flex-end; gap: 16px; margin-bottom: 24px; flex-wrap: wrap; }
.section-kicker { font-size: 11px; font-weight: 750; letter-spacing: .08em; text-transform: uppercase; color: var(--primary); margin: 0 0 4px; }
h1 { font-size: 28px; font-weight: 800; margin: 0 0 6px; color: var(--text-primary); }
.subtitle { color: var(--text-secondary); margin: 0; font-size: 14px; max-width: 640px; }
.panel { background: var(--surface); border: 1px solid var(--border); border-radius: var(--radius-md); padding: 20px 24px; }
.panel-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 16px; }
.panel-header h2 { font-size: 17px; font-weight: 750; margin: 0 0 2px; }
.panel-sub { font-size: 12px; color: var(--text-muted); margin: 0; }
.mini-table { width: 100%; border-collapse: collapse; font-size: 13px; }
.mini-table th { text-align: left; font-size: 11px; text-transform: uppercase; color: var(--text-muted); padding: 8px 10px; border-bottom: 1px solid var(--border); }
.mini-table td { padding: 10px; border-bottom: 1px solid var(--border); }
.empty-inline { padding: 24px; text-align: center; color: var(--text-muted); font-size: 13px; }
.modal-form { display: flex; flex-direction: column; gap: 10px; }
.modal-form label { font-size: 12px; font-weight: 700; color: var(--text-secondary); }
</style>
