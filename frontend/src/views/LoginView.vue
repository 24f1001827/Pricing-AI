<template>
  <div class="auth-screen pi-backdrop">
    <header class="auth-top">
      <RouterLink class="brand-link" :to="{ name: 'home' }">
        <div class="brand-mark">
          <svg width="16" height="16" viewBox="0 0 16 16" fill="none" aria-hidden="true">
            <path d="M2.5 11.5L6 8L8.8 10.5L13.5 4.5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
            <circle cx="13.5" cy="4.5" r="1.5" fill="currentColor"/>
          </svg>
        </div>
        <span>Pricing AI</span>
      </RouterLink>
      <RouterLink class="top-switch" :to="{ name: 'register' }">Create account →</RouterLink>
    </header>

    <main class="auth-center">
      <form class="auth-box pi-surface" @submit.prevent="submit">
        <div class="box-head">
          <h1>Sign in to your workspace</h1>
          <p>Enter your credentials to view forecasts, inventory, and reports.</p>
        </div>

        <div v-if="error" class="pi-banner danger" role="alert" style="margin-bottom: 16px">
          <span>{{ error }}</span>
        </div>

        <label class="f-label">
          <span>Work email</span>
          <input v-model.trim="form.email" type="email" autocomplete="email" placeholder="you@company.com" required />
        </label>

        <label class="f-label">
          <span>Password</span>
          <input v-model="form.password" type="password" autocomplete="current-password" placeholder="••••••••" required minlength="8" maxlength="128" />
        </label>

        <button class="f-submit" type="submit" :disabled="loading">
          {{ loading ? 'Signing in…' : 'Continue to Workspace' }}
        </button>

        <p class="box-foot">
          New to Pricing AI? <RouterLink :to="{ name: 'register' }">Set up an owner account</RouterLink>
        </p>
      </form>
    </main>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import api from '@/services/api'

const router = useRouter()
const authStore = useAuthStore()
const loading = ref(false)
const error = ref('')
const form = reactive({ email: '', password: '' })

async function submit() {
  error.value = ''
  loading.value = true
  try {
    await api.post('/auth/login', form)
    await authStore.fetchUser()
    if (!authStore.isAuthenticated) throw new Error('Session could not be established.')
    router.push({ name: 'dashboard' })
  } catch (err) {
    error.value = err.response?.data?.detail || err.message || 'Sign-in could not be completed. Please try again.'
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.auth-screen {
  min-height: 100vh;
  display: flex;
  flex-direction: column;
}

.auth-top {
  max-width: 1120px;
  width: 100%;
  margin: 0 auto;
  height: 64px;
  padding: 0 24px;
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.brand-link {
  display: inline-flex;
  align-items: center;
  gap: 9px;
  font-family: var(--font-display);
  font-size: 14.5px;
  font-weight: 700;
  color: var(--ink);
}

.brand-mark {
  width: 28px;
  height: 28px;
  border-radius: 7px;
  background: var(--brand);
  color: #ffffff;
  display: grid;
  place-items: center;
}

.top-switch {
  font-size: 13px;
  font-weight: 550;
  color: var(--ink-2);
}

.top-switch:hover {
  color: var(--ink);
}

.auth-center {
  flex: 1;
  display: grid;
  place-items: center;
  padding: 24px;
}

.auth-box {
  width: min(100%, 400px);
  padding: 32px;
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-md);
}

.box-head {
  margin-bottom: 22px;
}

.box-head h1 {
  font-size: 22px;
  font-weight: 750;
  letter-spacing: -0.03em;
}

.box-head p {
  margin-top: 5px;
  font-size: 13px;
  color: var(--ink-3);
}

.f-label {
  display: block;
  margin-bottom: 14px;
}

.f-label span {
  display: block;
  margin-bottom: 5px;
  font-size: 12px;
  font-weight: 600;
  color: var(--ink-2);
}

.f-label input {
  width: 100%;
  height: 38px;
  border: 1px solid var(--hairline-strong);
  border-radius: 8px;
  padding: 0 12px;
  color: var(--ink);
  background: var(--surface);
  font: inherit;
  font-size: 13.5px;
  outline: none;
  transition: border-color 0.14s, box-shadow 0.14s;
}

.f-label input:focus {
  border-color: var(--brand);
  box-shadow: 0 0 0 3px var(--brand-ring);
}

.f-submit {
  width: 100%;
  height: 40px;
  margin-top: 6px;
  border: 0;
  border-radius: 8px;
  background: var(--brand);
  color: #ffffff;
  font-size: 13.5px;
  font-weight: 600;
  cursor: pointer;
  transition: background 0.14s;
}

.f-submit:hover:not(:disabled) {
  background: var(--brand-hover);
}

.f-submit:disabled {
  opacity: 0.65;
  cursor: wait;
}

.box-foot {
  margin-top: 18px;
  padding-top: 16px;
  border-top: 1px solid var(--hairline);
  text-align: center;
  font-size: 12.5px;
  color: var(--ink-3);
}

.box-foot a {
  font-weight: 600;
  color: var(--brand);
}
</style>
