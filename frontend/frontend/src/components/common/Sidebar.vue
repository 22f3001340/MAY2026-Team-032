<template>
  <aside class="sidebar">
    <div class="sidebar-header">
      <span class="sidebar-logo">📖</span>
      <span class="sidebar-title">{{ title }}</span>
    </div>
    <nav class="sidebar-nav">
      <router-link
        v-for="link in links"
        :key="link.to"
        :to="link.to"
        class="sidebar-link"
        :class="{ active: isActive(link) }"
      >
        <span class="sidebar-link-icon">{{ link.icon }}</span>
        <span class="sidebar-link-label">{{ link.label }}</span>
      </router-link>
      <div class="sidebar-footer">
        <slot name="footer" />
      </div>
    </nav>
  </aside>
</template>

<script setup>
import { useRoute } from 'vue-router'

const props = defineProps({
  links: { type: Array, required: true },
  title: { type: String, default: 'Library' },
})

const route = useRoute()

function isActive(link) {
  if (link.exact) return route.path === link.to
  return route.path.startsWith(link.to)
}
</script>

<style scoped>
.sidebar {
  width: var(--sidebar-width);
  background: var(--bg-sidebar);
  color: var(--text-sidebar);
  display: flex;
  flex-direction: column;
  position: fixed;
  top: 0;
  left: 0;
  bottom: 0;
  z-index: 100;
  overflow-y: auto;
}
.sidebar-header {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 20px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.08);
}
.sidebar-logo {
  font-size: 1.6rem;
}
.sidebar-title {
  font-size: 1.05rem;
  font-weight: 700;
  color: #fff;
  letter-spacing: -0.01em;
}
.sidebar-nav {
  flex: 1;
  padding: 12px;
  display: flex;
  flex-direction: column;
  gap: 2px;
}
.sidebar-footer {
  margin-top: auto;
  padding-top: 12px;
  border-top: 1px solid rgba(255, 255, 255, 0.08);
}
.sidebar-link {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px 14px;
  border-radius: var(--radius);
  color: var(--text-sidebar);
  transition: all var(--transition);
  font-size: 0.9rem;
  font-weight: 500;
}
.sidebar-link:hover {
  background: var(--bg-sidebar-hover);
  color: #fff;
}
.sidebar-link.active {
  background: var(--bg-sidebar-active);
  color: var(--text-sidebar-active);
}
.sidebar-link-icon {
  font-size: 1.1rem;
  width: 22px;
  text-align: center;
}
.sidebar-link-label {
  white-space: nowrap;
}
</style>
