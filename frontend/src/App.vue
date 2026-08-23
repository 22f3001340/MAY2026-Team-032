<script setup>
import { onMounted, watch } from 'vue'
import { useBookStore } from './stores/books'
import { useAuthStore } from './stores/auth'
import { useBorrowStore } from './stores/borrows'
import { useActivityLogStore } from './stores/activityLog'
import { useNotificationStore } from './stores/notifications'

const bookStore = useBookStore()
const authStore = useAuthStore()
const borrowStore = useBorrowStore()
const activityLogStore = useActivityLogStore()
const notifStore = useNotificationStore()

async function loadUserData() {
  if (authStore.isLoggedIn) {
    await bookStore.fetchBooks()
    if (authStore.isAdmin) {
      await authStore.fetchUsers()
      await borrowStore.fetchAllBorrows()
      await activityLogStore.fetchLogs()
      await borrowStore.fetchRenewalRequests()
    } else {
      const userId = authStore.currentUser.id
      await borrowStore.fetchMemberBorrows(userId)
      await notifStore.fetchMemberNotifications(userId)
    }
  }
}

onMounted(async () => {
  // Item #13: Refresh user session from server before anything else
  if (authStore.isLoggedIn) {
    await authStore.refreshCurrentUser()
  }
  await loadUserData()
})

watch(() => authStore.isLoggedIn, async (newVal) => {
  if (newVal) {
    await loadUserData()
  }
})
</script>

<template>
  <router-view />
</template>
