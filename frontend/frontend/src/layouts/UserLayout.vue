<template>
  <div class="layout">
    <Sidebar :links="userLinks" title="LibStack Library" />
    <div class="layout-main">
      <Navbar />
      <main class="layout-content">
        <router-view />
      </main>
    </div>
  </div>
</template>

<script setup>
import Sidebar from '../components/common/Sidebar.vue'
import Navbar from '../components/common/Navbar.vue'

const userLinks = [
  { to: '/user', icon: '📊', label: 'Dashboard', exact: true },
  { to: '/user/catalogue', icon: '📚', label: 'Book Catalogue' },
  { to: '/user/active', icon: '📖', label: 'Active Borrowings' },
  { to: '/user/history', icon: '📋', label: 'Borrow History' },
  { to: '/user/renew', icon: '🔄', label: 'Renew Book' },
  { to: '/user/notifications', icon: '🔔', label: 'Notifications' },
  { to: '/user/recommendations', icon: '✨', label: 'Recommended for You' },
  { to: '/user/chat', icon: '🤖', label: 'AI Assistant' },
  { to: '/user/profile', icon: '👤', label: 'My Profile' },
]
</script>

<style scoped>
.layout { display: flex; min-height: 100vh; }
.layout-main {
  flex: 1; margin-left: var(--sidebar-width);
  display: flex; flex-direction: column; min-height: 100vh;
}
.layout-content { flex: 1; padding-top: var(--navbar-height); }
</style>
