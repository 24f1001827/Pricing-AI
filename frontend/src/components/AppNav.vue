<template>
  <nav class="navbar">
    <div class="nav-brand" @click="router.push('/dashboard')">
      <div class="brand-icon">PI</div>
      <span class="brand-name">Pricing Intelligence</span>
    </div>
    <div class="nav-links">
      <router-link to="/dashboard" class="nav-link"><n-icon><GridOutline /></n-icon> Dashboard</router-link>
      <router-link to="/products" class="nav-link"><n-icon><CubeOutline /></n-icon> Products</router-link>
      <router-link to="/orders" class="nav-link"><n-icon><ReceiptOutline /></n-icon> Orders</router-link>
      <router-link to="/inventory" class="nav-link"><n-icon><LayersOutline /></n-icon> Inventory</router-link>
      <router-link to="/ab-tests" class="nav-link"><n-icon><FlaskOutline /></n-icon> A/B Tests</router-link>
      <router-link to="/reports" class="nav-link"><n-icon><DocumentTextOutline /></n-icon> Reports</router-link>
      <router-link v-if="authStore.canManage" to="/team" class="nav-link"><n-icon><PeopleOutline /></n-icon> Team</router-link>
    </div>
    <div class="nav-right">
      <n-popover trigger="click" placement="bottom-end" :width="360">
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
            No alerts right now. All SKUs look healthy.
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

      <div class="user-info">
        <img v-if="authStore.user?.profile_picture" :src="authStore.user.profile_picture" class="avatar" alt="" />
        <div class="user-details">
          <p class="user-name">{{ authStore.user?.name }} <n-tag size="tiny" style="margin-left: 4px">{{ authStore.role.toUpperCase() }}</n-tag></p>
          <p class="user-email">{{ authStore.user?.email }}</p>
        </div>
      </div>
      <n-button quaternary size="small" @click="handleLogout">Sign out</n-button>
    </div>
  </nav>
</template>

<script setup>
import { onMounted } from 'vue'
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
  NotificationsOutline,
  PeopleOutline,
  ReceiptOutline,
} from '@vicons/ionicons5'

const router = useRouter()
const authStore = useAuthStore()
const notifStore = useNotificationsStore()

onMounted(() => {
  notifStore.fetchNotifications()
})

function handleLogout() {
  authStore.logout()
  router.push({ name: 'login' })
}
</script>

<style scoped>
.navbar { background: rgba(255, 255, 255, .88); backdrop-filter: blur(14px); padding: 0 28px; height: 68px; display: flex; align-items: center; justify-content: space-between; gap: 16px; border-bottom: 1px solid var(--border); position: sticky; top: 0; z-index: 100; }
.nav-brand { display: flex; align-items: center; gap: 10px; cursor: pointer; flex-shrink: 0; }
.brand-icon { width: 34px; height: 34px; background: var(--primary); border-radius: 10px; display: flex; align-items: center; justify-content: center; font-size: 11px; font-weight: 800; letter-spacing: .04em; color: white; }
.brand-name { font-size: 15px; font-weight: 750; color: var(--text-primary); letter-spacing: -.02em; }
.nav-links { display: flex; gap: 2px; overflow-x: auto; scrollbar-width: none; }
.nav-links::-webkit-scrollbar { display: none; }
.nav-link { display: flex; align-items: center; gap: 6px; padding: 7px 11px; border-radius: var(--radius-sm); color: var(--text-secondary); font-size: 13px; font-weight: 600; transition: all .15s; text-decoration: none; white-space: nowrap; }
.nav-link:hover { background: var(--surface-2); color: var(--text-primary); }
.nav-link.router-link-active { background: var(--primary-light); color: var(--primary); font-weight: 650; }
.nav-right { display: flex; align-items: center; gap: 12px; flex-shrink: 0; }
.user-info { display: flex; align-items: center; gap: 10px; padding-left: 8px; border-left: 1px solid var(--border); }
.avatar { width: 32px; height: 32px; border-radius: 50%; border: 1.5px solid var(--border); }
.user-name { font-size: 13px; font-weight: 650; color: var(--text-primary); margin: 0 0 1px; display: flex; align-items: center; gap: 4px; }
.user-email { font-size: 11px; color: var(--text-muted); margin: 0; }
@media (max-width: 1024px) {
  .brand-name, .user-details { display: none; }
  .user-info { border-left: 0; padding-left: 0; }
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
@media (max-width: 720px) { .navbar { padding: 0 18px; } .brand-name, .user-details { display: none; } .nav-link { padding: 9px; font-size: 0; } .nav-link :deep(.n-icon) { font-size: 18px; } }
</style>
