<template>
  <aside class="rail">
    <div class="rail-head">
      <button class="brand-btn" @click="router.push('/dashboard')" aria-label="Go to Dashboard">
        <div class="brand-mark">
          <svg width="16" height="16" viewBox="0 0 16 16" fill="none" aria-hidden="true">
            <path d="M2.5 11.5L6 8L8.8 10.5L13.5 4.5" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/>
            <circle cx="13.5" cy="4.5" r="1.5" fill="currentColor"/>
          </svg>
        </div>
        <div class="brand-text">
          <span class="brand-title">Pricing AI</span>
          <span class="brand-workspace">{{ roleLabel }} Workspace</span>
        </div>
      </button>

      <button class="mobile-menu-btn" aria-label="Toggle menu" @click="mobileOpen = !mobileOpen">
        <n-icon size="20"><MenuOutline /></n-icon>
      </button>
    </div>

    <nav class="rail-nav" :class="{ open: mobileOpen }">
      <div class="rail-section">
        <span class="rail-section-label">Workspace</span>
        <router-link to="/dashboard" class="rail-link" @click="mobileOpen = false">
          <n-icon class="rail-icon"><GridOutline /></n-icon>
          <span>Overview</span>
        </router-link>
        <button v-if="latestJobId" class="rail-link rail-link-btn" :class="{ 'router-link-active': isPredictionsRoute }" @click="goToInsights">
          <n-icon class="rail-icon"><SparklesOutline /></n-icon>
          <span>Price Insights</span>
          <span class="live-dot" title="Active forecast"></span>
        </button>
      </div>

      <div class="rail-section">
        <span class="rail-section-label">Operations</span>
        <router-link to="/products" class="rail-link" @click="mobileOpen = false">
          <n-icon class="rail-icon"><CubeOutline /></n-icon>
          <span>Catalog</span>
        </router-link>
        <router-link to="/orders" class="rail-link" @click="mobileOpen = false">
          <n-icon class="rail-icon"><ReceiptOutline /></n-icon>
          <span>Sales &amp; Orders</span>
        </router-link>
        <router-link to="/inventory" class="rail-link" @click="mobileOpen = false">
          <n-icon class="rail-icon"><LayersOutline /></n-icon>
          <span>Inventory</span>
        </router-link>
      </div>

      <div class="rail-section">
        <span class="rail-section-label">Growth &amp; Reports</span>
        <router-link to="/ab-tests" class="rail-link" @click="mobileOpen = false">
          <n-icon class="rail-icon"><FlaskOutline /></n-icon>
          <span>Price Experiments</span>
        </router-link>
        <router-link to="/reports" class="rail-link" @click="mobileOpen = false">
          <n-icon class="rail-icon"><DocumentTextOutline /></n-icon>
          <span>Reports</span>
        </router-link>
      </div>

      <div v-if="authStore.canManage" class="rail-section">
        <span class="rail-section-label">Settings</span>
        <router-link to="/team" class="rail-link" @click="mobileOpen = false">
          <n-icon class="rail-icon"><PeopleOutline /></n-icon>
          <span>Team Access</span>
        </router-link>
      </div>

      <div class="mobile-signout">
        <span class="mobile-user-name">{{ authStore.user?.name }}</span>
        <n-button size="small" @click="handleLogout">Sign out</n-button>
      </div>
    </nav>

    <div class="rail-foot">
      <div class="profile-row">
        <img v-if="authStore.user?.profile_picture" :src="authStore.user.profile_picture" class="profile-avatar" alt="" />
        <div v-else class="profile-initials">{{ initials }}</div>
        <div class="profile-meta">
          <p class="profile-name">{{ authStore.user?.name || 'Account' }}</p>
          <p class="profile-email">{{ authStore.user?.email }}</p>
        </div>
        <button class="signout-icon-btn" title="Sign out" aria-label="Sign out" @click="handleLogout">
          <n-icon size="16"><LogOutOutline /></n-icon>
        </button>
      </div>
    </div>
  </aside>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useNotificationsStore } from '@/stores/notifications'
import { useTrainingStore } from '@/stores/training'
import { NButton, NIcon } from 'naive-ui'
import {
  CubeOutline,
  DocumentTextOutline,
  FlaskOutline,
  GridOutline,
  LayersOutline,
  LogOutOutline,
  MenuOutline,
  PeopleOutline,
  ReceiptOutline,
  SparklesOutline,
} from '@vicons/ionicons5'

const router = useRouter()
const route = useRoute()
const authStore = useAuthStore()
const notifStore = useNotificationsStore()
const trainingStore = useTrainingStore()
const mobileOpen = ref(false)

const isPredictionsRoute = computed(() => route.name === 'predictions')

const latestJobId = computed(() => {
  const completed = trainingStore.jobs?.find((j) => j.status === 'completed')
  return completed?.unique_id || null
})

const initials = computed(() => {
  const name = authStore.user?.name || 'U'
  return name.split(' ').map((w) => w[0]).join('').slice(0, 2).toUpperCase()
})

const roleLabel = computed(() => {
  if (authStore.role === 'admin') return 'Admin'
  if (authStore.role === 'employee') return 'Staff'
  return 'Owner'
})

function goToInsights() {
  mobileOpen.value = false
  if (latestJobId.value) {
    router.push({ name: 'predictions', params: { uniqueId: latestJobId.value } })
  }
}

onMounted(() => {
  notifStore.fetchNotifications()
  if (!trainingStore.jobs?.length) {
    trainingStore.fetchHistory().catch(() => {})
  }
})

function handleLogout() {
  authStore.logout()
  router.push({ name: 'login' })
}
</script>

<style scoped>
.rail {
  width: 236px;
  flex-shrink: 0;
  background: var(--bg-subtle);
  border-right: 1px solid var(--hairline);
  display: flex;
  flex-direction: column;
  position: sticky;
  top: 0;
  height: 100vh;
  z-index: 90;
  user-select: none;
}

.rail-head {
  height: 56px;
  padding: 0 14px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-bottom: 1px solid var(--hairline);
}

.brand-btn {
  border: 0;
  background: transparent;
  padding: 4px;
  display: flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
  text-align: left;
  border-radius: var(--radius-sm);
}

.brand-mark {
  width: 28px;
  height: 28px;
  border-radius: 7px;
  background: var(--brand);
  color: #ffffff;
  display: grid;
  place-items: center;
  flex-shrink: 0;
  box-shadow: 0 1px 2px rgba(13, 110, 82, 0.25);
}

.brand-text {
  display: flex;
  flex-direction: column;
}

.brand-title {
  font-family: var(--font-display);
  font-size: 13.5px;
  font-weight: 700;
  color: var(--ink);
  letter-spacing: -0.02em;
  line-height: 1.15;
}

.brand-workspace {
  font-size: 11px;
  color: var(--ink-3);
  font-weight: 500;
}

.mobile-menu-btn {
  display: none;
  border: 1px solid var(--hairline);
  background: var(--surface);
  border-radius: 7px;
  padding: 5px;
  color: var(--ink);
  cursor: pointer;
}

.rail-nav {
  flex: 1;
  overflow-y: auto;
  padding: 14px 10px;
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.rail-section {
  display: flex;
  flex-direction: column;
  gap: 1px;
}

.rail-section-label {
  font-size: 10.5px;
  font-weight: 600;
  color: var(--ink-4);
  padding: 0 10px 5px;
  letter-spacing: 0.02em;
}

.rail-link {
  width: 100%;
  border: 0;
  background: transparent;
  display: flex;
  align-items: center;
  gap: 9px;
  padding: 7px 10px;
  border-radius: 7px;
  color: var(--ink-2);
  font-size: 13px;
  font-weight: 500;
  text-decoration: none;
  cursor: pointer;
  transition: background 0.12s ease, color 0.12s ease;
  text-align: left;
}

.rail-link:hover {
  background: rgba(12, 17, 15, 0.045);
  color: var(--ink);
}

.rail-link.router-link-active {
  background: var(--surface);
  color: var(--ink);
  font-weight: 600;
  box-shadow: 0 1px 2px rgba(12, 17, 15, 0.05), 0 0 0 1px var(--hairline);
}

.rail-link.router-link-active .rail-icon {
  color: var(--brand);
}

.rail-icon {
  font-size: 16px;
  color: var(--ink-3);
  flex-shrink: 0;
}

.live-dot {
  margin-left: auto;
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--brand);
}

.rail-foot {
  padding: 10px;
  border-top: 1px solid var(--hairline);
}

.profile-row {
  display: flex;
  align-items: center;
  gap: 9px;
  padding: 6px 8px;
  border-radius: 8px;
}

.profile-avatar,
.profile-initials {
  width: 28px;
  height: 28px;
  border-radius: 50%;
  flex-shrink: 0;
}

.profile-initials {
  background: var(--surface);
  border: 1px solid var(--hairline-strong);
  color: var(--ink);
  font-size: 10.5px;
  font-weight: 700;
  display: grid;
  place-items: center;
}

.profile-meta {
  flex: 1;
  min-width: 0;
}

.profile-name {
  font-size: 12.5px;
  font-weight: 600;
  color: var(--ink);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.profile-email {
  font-size: 11px;
  color: var(--ink-3);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.signout-icon-btn {
  border: 0;
  background: transparent;
  color: var(--ink-3);
  padding: 5px;
  border-radius: 6px;
  cursor: pointer;
  display: grid;
  place-items: center;
}

.signout-icon-btn:hover {
  background: rgba(12, 17, 15, 0.06);
  color: var(--ink);
}

.mobile-signout {
  display: none;
}

@media (max-width: 960px) {
  .rail {
    width: 100%;
    height: auto;
    border-right: 0;
    border-bottom: 1px solid var(--hairline);
  }
  .mobile-menu-btn {
    display: inline-flex;
  }
  .rail-nav {
    display: none;
    background: var(--surface);
    border-top: 1px solid var(--hairline);
  }
  .rail-nav.open {
    display: flex;
  }
  .rail-foot {
    display: none;
  }
  .mobile-signout {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-top: 10px;
    border-top: 1px solid var(--hairline);
  }
  .mobile-user-name {
    font-size: 12.5px;
    font-weight: 600;
  }
}
</style>
