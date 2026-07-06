<template>
  <div class="layout">
    <Sidebar :links="adminLinks" title="LibStack Admin" />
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

const adminLinks = [
  { to: '/admin', icon: '📊', label: 'Dashboard', exact: true },
  { to: '/admin/catalogue', icon: '📚', label: 'Book Catalogue' },
  { to: '/admin/members', icon: '👥', label: 'Members' },
  { to: '/admin/issue', icon: '📤', label: 'Issue Book' },
  { to: '/admin/returns', icon: '📥', label: 'Return Book' },
  { to: '/admin/renewals', icon: '🔄', label: 'Renewals' },
  { to: '/admin/reminders', icon: '🔔', label: 'Reminders' },
  { to: '/admin/history', icon: '🕐', label: 'History' },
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
