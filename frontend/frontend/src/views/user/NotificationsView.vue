<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">Notifications</h2>
      <button v-if="notifications.length > 0" class="btn btn-ghost btn-sm" @click="markAllRead">Mark all as read</button>
    </div>

    <div v-if="isLoading" class="card">
      <div class="empty-state"><div class="empty-state-icon">⏳</div><p class="empty-state-text">Loading notifications...</p></div>
    </div>

    <div v-else-if="notifications.length === 0" class="card">
      <div class="empty-state">
        <div class="empty-state-icon">🔔</div>
        <p class="empty-state-text">No notifications</p>
        <p class="empty-state-sub">You'll receive alerts for due books and renewal updates from the library.</p>
      </div>
    </div>

    <div v-else class="notif-list">
      <div
        v-for="notif in notifications"
        :key="notif.id"
        class="notif-item card"
        :class="{ unread: !notif.readStatus }"
        @click="markRead(notif.id)"
      >
        <div class="notif-icon" :class="notif.type">
          <span v-if="notif.type === 'due_soon'">⏰</span>
          <span v-else-if="notif.type === 'overdue'">⚠️</span>
          <span v-else-if="notif.type === 'manual_reminder'">🔔</span>
          <span v-else-if="notif.type === 'renewal_approved'">✅</span>
          <span v-else-if="notif.type === 'renewal_rejected'">❌</span>
          <span v-else>ℹ️</span>
        </div>
        <div class="notif-content">
          <p class="notif-message">{{ notif.message }}</p>
          <span class="notif-time">{{ formatTime(notif.sentAt) }}</span>
        </div>
        <div v-if="!notif.readStatus" class="notif-dot"></div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import { useAuthStore } from '../../stores/auth'
import { useNotificationStore } from '../../stores/notifications'

const auth = useAuthStore()
const notifStore = useNotificationStore()
const isLoading = ref(false)

const notifications = computed(() => notifStore.getMemberNotifications(auth.currentUser?.id))

onMounted(async () => {
  isLoading.value = true
  await notifStore.fetchMemberNotifications(auth.currentUser?.id)
  isLoading.value = false
})

async function markRead(id) { await notifStore.markAsRead(id) }
async function markAllRead() { await notifStore.markAllAsRead(auth.currentUser?.id) }

function formatTime(isoString) {
  if (!isoString) return ''
  const date = new Date(isoString)
  const now = new Date()
  const diffMs = now - date
  const diffMins = Math.floor(diffMs / 60000)
  if (diffMins < 1) return 'Just now'
  if (diffMins < 60) return `${diffMins}m ago`
  const diffHours = Math.floor(diffMins / 60)
  if (diffHours < 24) return `${diffHours}h ago`
  return date.toLocaleDateString()
}
</script>

<style scoped>
.notif-list { display: flex; flex-direction: column; gap: 8px; }
.notif-item {
  display: flex; align-items: center; gap: 14px;
  padding: 14px 20px; cursor: pointer; transition: all var(--transition); position: relative;
}
.notif-item:hover { background: var(--bg); }
.notif-item.unread { border-left: 3px solid var(--primary); background: var(--primary-light); }
.notif-icon {
  width: 40px; height: 40px; border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
  font-size: 1.1rem; flex-shrink: 0;
}
.notif-icon.due_soon { background: var(--warning-light); }
.notif-icon.overdue { background: var(--danger-light); }
.notif-icon.manual_reminder { background: var(--info-light); }
.notif-icon.renewal_approved { background: var(--success-light); }
.notif-icon.renewal_rejected { background: var(--danger-light); }
.notif-content { flex: 1; }
.notif-message { font-size: 0.9rem; font-weight: 500; }
.notif-time { font-size: 0.75rem; color: var(--text-light); margin-top: 2px; display: block; }
.notif-dot {
  width: 8px; height: 8px; border-radius: 50%;
  background: var(--primary); flex-shrink: 0;
}
</style>
