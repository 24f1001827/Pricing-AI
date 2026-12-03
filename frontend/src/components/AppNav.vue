<template>
  <aside class="sidebar">
    <!-- Top Brand + Mobile Menu Toggle + Notification Bell -->
    <div class="sidebar-top">
      <div class="nav-brand" @click="router.push('/dashboard')">
        <div class="brand-icon">PI</div>
        <div>
          <span class="brand-name">Pricing Intelligence</span>
          <span class="brand-sub">Commerce Workspace</span>
        </div>
      </div>

      <div class="top-actions">
        <n-popover trigger="click" placement="right-start" :width="360">
          <template #trigger>
            <n-badge :value="notifStore.unreadCount" :max="99" :show="notifStore.unreadCount > 0">
              <n-button quaternary circle size="small" aria-label="Notifications" @click="notifStore.fetchNotifications()">
                <template #icon><n-icon><NotificationsOutline /></n-icon></template>
              </n-button>
            </n-badge>
          </template>
          <div class="notif-panel">
            <div class="notif-header">
              <strong>Alerts &amp; Notifications</strong>
              <div style="display: flex; gap: 6px">
                <n-button text size="tiny" @click="notifStore.checkInventory()">Scan Stock</n-button>
                <n-button v-if="notifStore.unreadCount > 0" text size="tiny" type="primary" @click="notifStore.markAllRead()">Mark all read</n-button>
              </div>
            </div>
            <div v-if="!notifStore.items.length" class="notif-empty">
              No alerts right now. All products look healthy.
            </div>
            <div v-else class="notif-list">
              <div
                v-for="item in notifStore.items"
                :key="item.id"
                class="notif-item"
                :class="{ unread: !item.is_read, critical: item.severity === 'critical' }"
              >
                <div class="notif-item-top">
                  <n-tag :type="item.severity === 'critical' ? 'error' : item.severity === 'warning' ? 'warning' : 'info'" size="tiny">
                    {{ item.type.replace('_', ' ') }}
                  </n-tag>
                  <div style="display: flex; gap: 6px">
                    <n-button v-if="!item.is_read" text size="tiny" @click="notifStore.markRead(item.id)">Read</n-button>
                    <n-button text size="tiny" @click="notifStore.dismiss(item.id)">Dismiss</n-button>
                  </div>
                </div>
                <p class="notif-title" @click="router.push('/inventory')">{{ item.title }}</p>
                <p class="notif-msg">{{ item.message }}</p>
              </div>
            </div>
          </div>
        </n-popover>

        <button class="mobile-toggle" aria-label="Toggle navigation" @click="mobileOpen = !mobileOpen">
          <n-icon size="20"><MenuOutline /></n-icon>
        </button>
      </div>
    </div>

    <!-- Grouped Navigation -->
    <nav class="sidebar-nav" :class="{ open: mobileOpen }">
      <div class="nav-group">
        <p class="nav-group-label">Overview</p>
        <router-link to="/dashboard" class="nav-link" @click="mobileOpen = false">
          <n-icon><GridOutline /></n-icon><span>Dashboard</span>
        </router-link>
      </div>

      <div class="nav-group">
        <p class="nav-group-label">Catalog &amp; Sales</p>
        <router-link to="/products" class="nav-link" @click="mobileOpen = false">
          <n-icon><CubeOutline /></n-icon><span>Products</span>
        </router-link>
        <router-link to="/orders" class="nav-link" @click="mobileOpen = false">
          <n-icon><ReceiptOutline /></n-icon><span>Orders</span>
        </router-link>
        <router-link to="/inventory" class="nav-link" @click="mobileOpen = false">
          <n-icon><LayersOutline /></n-icon><span>Inventory</span>
        </router-link>
      </div>

      <div class="nav-group">
        <p class="nav-group-label">Intelligence</p>
        <router-link to="/ab-tests" class="nav-link" @click="mobileOpen = false">
          <n-icon><FlaskOutline /></n-icon><span>A/B Tests</span>
        </router-link>
        <router-link to="/reports" class="nav-link" @click="mobileOpen = false">
          <n-icon><DocumentTextOutline /></n-icon><span>Reports</span>
        </router-link>
      </div>

      <div v-if="authStore.canManage" class="nav-group">
        <p class="nav-group-label">Workspace</p>
        <router-link to="/team" class="nav-link" @click="mobileOpen = false">
          <n-icon><PeopleOutline /></n-icon><span>Team</span>
        </router-link>
      </div>

      <!-- Mobile Sign out -->
      <div class="mobile-user-bar">
        <span>{{ authStore.user?.name }} ({{ authStore.role }})</span>
        <n-button size="small" @click="handleLogout">Sign out</n-button>
      </div>
    </nav>

    <!-- Bottom Pinned User Profile -->
    <div class="sidebar-footer">
      <div class="user-card">
        <img v-if="authStore.user?.profile_picture" :src="authStore.user.profile_picture" class="avatar" alt="" />
        <div v-else class="avatar-fallback">{{ initials }}</div>
        <div class="user-details">
          <p class="user-name">{{ authStore.user?.name }}</p>
          <div class="user-meta">
            <span class="role-pill">{{ roleLabel }}</span>
          </div>
        </div>
        <n-button quaternary size="tiny" @click="handleLogout" title="Sign out">
          <template #icon><n-icon><LogOutOutline /></n-icon></template>
        </n-button>
      </div>
    </div>
  </aside>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '@/stores/auth'
import { useNotificationsStore } from '@/stores/notifications'
import { NBadge, NButton, NIcon, NPopover, NTag } from 'naive-ui'
import {
  CubeOutline,
  DocumentTextOutline,
  FlaskOutline,
  GridOutline,
  LayersOutline,
  LogOutOutline,
  MenuOutline,
  NotificationsOutline,
  PeopleOutline,
  ReceiptOutline,
} from '@vicons/ionicons5'

const router = useRouter()
const authStore = useAuthStore()
const notifStore = useNotificationsStore()
const mobileOpen = ref(false)

const initials = computed(() => {
  const name = authStore.user?.name || 'U'
  return name.split(' ').map((w) => w[0]).join('').slice(0, 2).toUpperCase()
})

const roleLabel = computed(() => {
  const r = authStore.role
  if (r === 'admin') return 'Admin'
  if (r === 'employee') return 'Staff'
  return 'Owner'
})

onMounted(() => {
  notifStore.fetchNotifications()
})

function handleLogout() {
  authStore.logout()
  router.push({ name: 'login' })
}
</script>

<style scoped>
.sidebar {
  width: 248px;
  flex-shrink: 0;
  background: var(--surface);
  border-right: 1px solid var(--border);
  display: flex;
  flex-direction: column;
  position: sticky;
  top: 0;
  height: 100vh;
  z-index: 100;
}

.sidebar-top {
  padding: 18px 16px 14px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  border-bottom: 1px solid var(--border);
}

.nav-brand {
  display: flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
}

.brand-icon {
  width: 32px;
  height: 32px;
  background: var(--primary);
  border-radius: 9px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 11px;
  font-weight: 800;
  letter-spacing: 0.04em;
  color: #ffffff;
  flex-shrink: 0;
}

.brand-name {
  display: block;
  font-size: 13.5px;
  font-weight: 750;
  color: var(--text-primary);
  letter-spacing: -0.02em;
  line-height: 1.2;
}

.brand-sub {
  display: block;
  font-size: 10.5px;
  color: var(--text-muted);
  font-weight: 500;
}

.top-actions {
  display: flex;
  align-items: center;
  gap: 6px;
}

.mobile-toggle {
  display: none;
  border: 1px solid var(--border);
  background: var(--surface);
  border-radius: 8px;
  padding: 5px;
  color: var(--text-primary);
  cursor: pointer;
}

.sidebar-nav {
  flex: 1;
  overflow-y: auto;
  padding: 16px 12px;
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.nav-group {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.nav-group-label {
  font-size: 10.5px;
  font-weight: 700;
  letter-spacing: 0.07em;
  text-transform: uppercase;
  color: var(--text-muted);
  padding: 0 10px 6px;
}

.nav-link {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 9px 11px;
  border-radius: 9px;
  color: var(--text-secondary);
  font-size: 13.5px;
  font-weight: 550;
  transition: all 0.14s ease;
  text-decoration: none;
}

.nav-link:hover {
  background: var(--surface-2);
  color: var(--text-primary);
}

.nav-link.router-link-active {
  background: var(--primary-light);
  color: var(--primary);
  font-weight: 650;
}

.sidebar-footer {
  padding: 12px;
  border-top: 1px solid var(--border);
}

.user-card {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 8px 10px;
  border-radius: 10px;
  background: var(--bg);
  border: 1px solid var(--border);
}

.avatar,
.avatar-fallback {
  width: 32px;
  height: 32px;
  border-radius: 50%;
  flex-shrink: 0;
}

.avatar-fallback {
  background: var(--primary-light);
  color: var(--primary);
  display: grid;
  place-items: center;
  font-size: 11px;
  font-weight: 750;
}

.user-details {
  flex: 1;
  min-width: 0;
}

.user-name {
  font-size: 12.5px;
  font-weight: 650;
  color: var(--text-primary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.user-meta {
  margin-top: 1px;
}

.role-pill {
  font-size: 10px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.04em;
  color: var(--primary);
}

.mobile-user-bar {
  display: none;
}

.notif-panel { max-height: 420px; display: flex; flex-direction: column; gap: 10px; }
.notif-header { display: flex; justify-content: space-between; align-items: center; padding-bottom: 8px; border-bottom: 1px solid var(--border); }
.notif-empty { padding: 18px 8px; text-align: center; color: var(--text-muted); font-size: 13px; }
.notif-list { overflow-y: auto; max-height: 340px; display: flex; flex-direction: column; gap: 8px; }
.notif-item { padding: 10px; border-radius: 8px; border: 1px solid var(--border); background: var(--surface-2); }
.notif-item.unread { border-color: var(--primary); background: var(--surface); }
.notif-item.critical.unread { border-color: #d03050; }
.notif-item-top { display: flex; justify-content: space-between; align-items: center; margin-bottom: 4px; }
.notif-title { margin: 0 0 2px; font-size: 13px; font-weight: 700; cursor: pointer; color: var(--text-primary); }
.notif-msg { margin: 0; font-size: 12px; color: var(--text-secondary); line-height: 1.4; }

@media (max-width: 960px) {
  .sidebar {
    width: 100%;
    height: auto;
    position: sticky;
    top: 0;
    border-right: 0;
    border-bottom: 1px solid var(--border);
  }
  .mobile-toggle {
    display: inline-flex;
  }
  .sidebar-nav {
    display: none;
    padding: 12px 16px 16px;
    border-top: 1px solid var(--border);
  }
  .sidebar-nav.open {
    display: flex;
  }
  .sidebar-footer {
    display: none;
  }
  .mobile-user-bar {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-top: 10px;
    border-top: 1px solid var(--border);
    font-size: 13px;
    font-weight: 600;
  }
}
</style>
