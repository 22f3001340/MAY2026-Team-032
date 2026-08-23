<template>
  <div class="confirm-dialog">
    <div class="confirm-icon" :class="type">
      <span v-if="type === 'danger'">⚠</span>
      <span v-else-if="type === 'warning'">⚡</span>
      <span v-else>✓</span>
    </div>
    <p class="confirm-message">{{ message }}</p>
    <div class="confirm-actions">
      <button class="btn btn-outline" @click="$emit('cancel')">Cancel</button>
      <button class="btn" :class="type === 'danger' ? 'btn-danger' : type === 'warning' ? 'btn-warning' : 'btn-primary'" @click="$emit('confirm')">
        {{ confirmText }}
      </button>
    </div>
  </div>
</template>

<script setup>
defineProps({
  message: { type: String, required: true },
  confirmText: { type: String, default: 'Confirm' },
  type: { type: String, default: 'primary' },
})
defineEmits(['confirm', 'cancel'])
</script>

<style scoped>
.confirm-dialog {
  text-align: center;
  padding: 8px 0;
}
.confirm-icon {
  width: 56px;
  height: 56px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 1.5rem;
  margin: 0 auto 16px;
  font-weight: 700;
}
.confirm-icon.danger { background: var(--danger-light); color: var(--danger); }
.confirm-icon.warning { background: var(--warning-light); color: var(--warning); }
.confirm-icon.primary { background: var(--primary-light); color: var(--primary); }
.confirm-message {
  font-size: 1rem;
  color: var(--text-secondary);
  margin-bottom: 20px;
  line-height: 1.5;
}
.confirm-actions {
  display: flex;
  gap: 10px;
  justify-content: center;
}
</style>
