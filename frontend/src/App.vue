<script setup>
import { onMounted, watch } from 'vue'
import { useBookStore } from './stores/books'
import { useAuthStore } from './stores/auth'
import { useBorrowStore } from './stores/borrows'
import { useActivityLogStore } from './stores/activityLog'

const bookStore = useBookStore()
const authStore = useAuthStore()
const borrowStore = useBorrowStore()
const activityLogStore = useActivityLogStore()

async function loadUserData() {
  if (authStore.isLoggedIn) {
    if (authStore.isAdmin) {
      await authStore.fetchUsers()
      await borrowStore.fetchAllBorrows()
      await activityLogStore.fetchLogs()
    } else {
      await borrowStore.fetchMemberBorrows(authStore.currentUser.id)
    }
  }
}

onMounted(async () => {
  await bookStore.fetchBooks()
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
