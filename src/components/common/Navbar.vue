<template>
  <header class="navbar">
    <div class="navbar-right">
      <router-link v-if="!auth.isAdmin" to="/user/notifications" class="navbar-notification" title="Notifications">
        🔔
        <span v-if="unreadCount > 0" class="notification-badge">{{ unreadCount }}</span>
      </router-link>
      <div class="navbar-user">
        <div class="navbar-avatar">{{ initials }}</div>
        <div class="navbar-user-info">
          <span class="navbar-user-name">{{ auth.currentUser?.name }}</span>
          <span class="navbar-user-role">{{ auth.isAdmin ? 'Librarian' : auth.currentUser?.memberCode }}</span>
        </div>
      </div>
      <button class="btn btn-ghost btn-sm" @click="handleLogout" title="Logout">🚪</button>
    </div>
  </header>
</template>

<script setup>
import { computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../../stores/auth'
import { useNotificationStore } from '../../stores/notifications'

const auth = useAuthStore()
const notifStore = useNotificationStore()
const router = useRouter()

const initials = computed(() => {
  return auth.currentUser?.name?.split(' ').map(n => n[0]).join('').toUpperCase().slice(0, 2) || ''
})

const unreadCount = computed(() => {
  return notifStore.getUnreadCount(auth.currentUser?.id || 0)
})

onMounted(() => {
  if (!auth.isAdmin) {
    notifStore.runDueSoonCheck()
  }
})

function handleLogout() {
  auth.logout()
  router.push('/login')
}
</script>

<style scoped>
.navbar {
  position: fixed; top: 0; right: 0; left: var(--sidebar-width);
  height: var(--navbar-height); background: var(--bg-card);
  border-bottom: 1px solid var(--border-light);
  display: flex; align-items: center; justify-content: flex-end;
  padding: 0 24px; z-index: 99; box-shadow: var(--shadow-sm);
}
.navbar-right { display: flex; align-items: center; gap: 16px; }
.navbar-notification {
  position: relative; font-size: 1.3rem; padding: 4px;
  transition: transform var(--transition);
}
.navbar-notification:hover { transform: scale(1.1); }
.notification-badge {
  position: absolute; top: -2px; right: -4px;
  background: var(--danger); color: #fff;
  font-size: 0.6rem; font-weight: 700;
  width: 16px; height: 16px; border-radius: 50%;
  display: flex; align-items: center; justify-content: center;
}
.navbar-user { display: flex; align-items: center; gap: 10px; }
.navbar-avatar {
  width: 36px; height: 36px; border-radius: 50%;
  background: var(--primary); color: #fff;
  display: flex; align-items: center; justify-content: center;
  font-weight: 700; font-size: 0.8rem;
}
.navbar-user-info { display: flex; flex-direction: column; }
.navbar-user-name { font-weight: 600; font-size: 0.85rem; line-height: 1.2; }
.navbar-user-role { font-size: 0.72rem; color: var(--text-light); }
</style>
