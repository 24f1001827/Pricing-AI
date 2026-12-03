<template>
  <div class="auth-page pi-grid-bg">
    <div class="auth-shell">
      <section class="auth-aside" aria-label="Platform overview">
        <RouterLink class="brand" :to="{ name: 'home' }">
          <div class="brand-icon">PI</div>
          <span class="brand-name">Pricing Intelligence</span>
        </RouterLink>

        <div class="aside-copy">
          <p class="section-kicker">Workspace Setup</p>
          <h1>Launch your pricing &amp; inventory workspace in seconds.</h1>
          <p class="aside-sub">
            Create a Business Owner account to upload orders, train demand models, invite employees, and automate performance reports.
          </p>
        </div>

        <div class="aside-preview">
          <div class="aside-metric">
            <span class="m-label">Price Guardrails</span>
            <strong class="pi-mono">Min / Max Safe</strong>
          </div>
          <div class="aside-metric">
            <span class="m-label">Experiments</span>
            <strong class="pi-mono">A/B Tracker</strong>
          </div>
          <div class="aside-metric">
            <span class="m-label">Briefings</span>
            <strong class="pi-mono">HTML + PDF</strong>
          </div>
        </div>
      </section>

      <main class="auth-main">
        <section class="auth-card">
          <div class="card-heading">
            <p class="section-kicker">Secure Access</p>
            <h2>Create your account</h2>
            <p>Set up your private Pricing Intelligence workspace.</p>
          </div>

          <div v-if="error" class="auth-error" role="alert">{{ error }}</div>
          <div v-else-if="!registrationEnabled" class="auth-notice" role="status">
            Account registration is currently disabled. Contact an administrator or your Business Owner for an account.
          </div>

          <form @submit.prevent="submit">
            <label class="field">
              <span>Full name</span>
              <input v-model.trim="form.name" type="text" autocomplete="name" placeholder="Alex Rivera" required minlength="2" maxlength="100" :disabled="!registrationEnabled" />
            </label>
            <label class="field">
              <span>Email address</span>
              <input v-model.trim="form.email" type="email" autocomplete="email" placeholder="you@company.com" required :disabled="!registrationEnabled" />
            </label>
            <label class="field">
              <span>Password</span>
              <input v-model="form.password" type="password" autocomplete="new-password" placeholder="Min. 8 characters" required minlength="8" maxlength="128" :disabled="!registrationEnabled" />
            </label>
            <label class="field">
              <span>Confirm password</span>
              <input v-model="confirmPassword" type="password" autocomplete="new-password" placeholder="Re-enter password" required minlength="8" maxlength="128" :disabled="!registrationEnabled" />
            </label>

            <button class="submit-btn" type="submit" :disabled="loading || !registrationEnabled">
              {{ loading ? 'Creating account…' : 'Create account' }}
            </button>
          </form>

          <p class="auth-switch">
            Already have an account? <RouterLink :to="{ name: 'login' }">Sign in</RouterLink>
          </p>
        </section>
      </main>
    </div>
  </div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import api from '@/services/api'

const router = useRouter()
const authStore = useAuthStore()
const form = reactive({ name: '', email: '', password: '' })
const confirmPassword = ref('')
const registrationEnabled = ref(false)
const loading = ref(false)
const error = ref('')

onMounted(async () => {
  try {
    registrationEnabled.value = (await api.get('/auth/setup-status')).data.registration_enabled
  } catch {
    error.value = 'The service is unavailable. Please try again shortly.'
  }
})

async function submit() {
  error.value = ''
  if (form.password !== confirmPassword.value) {
    error.value = 'Passwords do not match.'
    return
  }
  loading.value = true
  try {
    await api.post('/auth/register', form)
    await authStore.fetchUser()
    if (!authStore.isAuthenticated) throw new Error('Session could not be established.')
    router.push({ name: 'dashboard' })
  } catch (err) {
    error.value = err.response?.data?.detail || err.message || 'Account creation could not be completed. Please try again.'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.auth-page {
  min-height: 100vh;
  display: grid;
  place-items: center;
  padding: 28px 24px;
}

.auth-shell {
  width: min(100%, 1060px);
  display: grid;
  grid-template-columns: 1.05fr 0.95fr;
  gap: 48px;
  align-items: center;
}

.auth-aside {
  display: flex;
  flex-direction: column;
  gap: 32px;
}

.brand {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  width: fit-content;
}

.brand-icon {
  width: 34px;
  height: 34px;
  background: var(--primary);
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 0.04em;
  color: #ffffff;
}

.brand-name {
  font-size: 15px;
  font-weight: 750;
  color: var(--text-primary);
  letter-spacing: -0.02em;
}

.section-kicker {
  font-size: 11px;
  font-weight: 750;
  letter-spacing: 0.08em;
  text-transform: uppercase;
  color: var(--primary);
  margin: 0 0 8px;
}

.aside-copy h1 {
  font-size: clamp(28px, 3.6vw, 40px);
  font-weight: 800;
  line-height: 1.1;
  letter-spacing: -0.035em;
  color: var(--text-primary);
}

.aside-sub {
  margin-top: 14px;
  font-size: 15px;
  line-height: 1.65;
  color: var(--text-secondary);
  max-width: 460px;
}

.aside-preview {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
}

.aside-metric {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 14px 16px;
  box-shadow: var(--shadow-xs);
}

.m-label {
  display: block;
  font-size: 11px;
  font-weight: 600;
  color: var(--text-muted);
  margin-bottom: 5px;
}

.aside-metric strong {
  font-size: 13px;
  color: var(--text-primary);
}

.auth-main {
  display: flex;
  justify-content: center;
}

.auth-card {
  width: min(100%, 440px);
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-md);
  padding: 34px;
}

.card-heading h2 {
  font-size: 26px;
  font-weight: 800;
  letter-spacing: -0.03em;
  color: var(--text-primary);
}

.card-heading p:last-child {
  margin: 8px 0 22px;
  font-size: 14px;
  color: var(--text-secondary);
  line-height: 1.5;
}

.auth-error {
  background: #fef2f2;
  border: 1px solid #fecaca;
  color: #991b1b;
  border-radius: 9px;
  padding: 11px 13px;
  font-size: 13px;
  font-weight: 600;
  margin-bottom: 16px;
}

.auth-notice {
  background: var(--primary-light);
  border: 1px solid #c5e3d6;
  color: var(--primary-dark);
  border-radius: 9px;
  padding: 11px 13px;
  font-size: 13px;
  font-weight: 500;
  margin-bottom: 16px;
  line-height: 1.45;
}

.field {
  display: block;
  margin-bottom: 14px;
}

.field span {
  display: block;
  margin-bottom: 6px;
  font-size: 12.5px;
  font-weight: 650;
  color: var(--text-secondary);
}

.field input {
  width: 100%;
  min-height: 44px;
  border: 1px solid var(--border-strong);
  border-radius: 9px;
  padding: 10px 13px;
  color: var(--text-primary);
  background: var(--surface);
  font: inherit;
  font-size: 14px;
  outline: none;
  transition: border-color 0.15s, box-shadow 0.15s;
}

.field input:focus {
  border-color: var(--primary);
  box-shadow: 0 0 0 3px var(--primary-ring);
}

.field input:disabled {
  background: var(--surface-2);
  cursor: not-allowed;
}

.submit-btn {
  width: 100%;
  min-height: 45px;
  margin-top: 6px;
  border: 0;
  border-radius: 9px;
  background: var(--primary);
  color: #ffffff;
  font-size: 14px;
  font-weight: 700;
  cursor: pointer;
  transition: background 0.15s;
}

.submit-btn:hover:not(:disabled) {
  background: var(--primary-dark);
}

.submit-btn:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.auth-switch {
  margin-top: 18px;
  text-align: center;
  font-size: 13px;
  color: var(--text-secondary);
}

.auth-switch a {
  font-weight: 650;
  color: var(--primary);
}

@media (max-width: 880px) {
  .auth-shell {
    grid-template-columns: 1fr;
    gap: 28px;
  }
  .aside-preview {
    display: none;
  }
}

@media (max-width: 520px) {
  .auth-card {
    padding: 24px;
  }
}
</style>
