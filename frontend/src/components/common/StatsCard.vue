<template>
  <div class="stats-card card" :style="{ borderLeft: `4px solid ${color}` }">
    <div class="stats-card-body">
      <div class="stats-card-info">
        <span class="stats-card-label">{{ label }}</span>
        <span class="stats-card-value">{{ value }}</span>
      </div>
      <div class="stats-card-icon" :style="{ background: color + '15', color }">
        <span>{{ icon }}</span>
      </div>
    </div>
  </div>
</template>

<script setup>
defineProps({
  label: { type: String, required: true },
  value: { type: [Number, String], required: true },
  icon: { type: String, default: '📊' },
  color: { type: String, default: '#2563eb' },
})
</script>

<style scoped>
.stats-card {
  padding: 20px;
  transition: transform var(--transition), box-shadow var(--transition);
}
.stats-card:hover {
  transform: translateY(-2px);
  box-shadow: var(--shadow-md);
}
.stats-card-body {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.stats-card-info {
  display: flex;
  flex-direction: column;
  gap: 4px;
}
.stats-card-label {
  font-size: 0.8rem;
  color: var(--text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.05em;
  font-weight: 500;
}
.stats-card-value {
  font-size: 1.8rem;
  font-weight: 700;
  color: var(--text);
}
.stats-card-icon {
  width: 48px;
  height: 48px;
  border-radius: var(--radius-md);
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.3rem;
}
</style>
