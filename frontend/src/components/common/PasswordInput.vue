<template>
  <div class="password-input-wrapper">
    <input
      :value="modelValue"
      @input="$emit('update:modelValue', $event.target.value)"
      :type="visible ? 'text' : 'password'"
      class="form-input password-input"
      :placeholder="placeholder"
      :required="required"
      :minlength="minlength"
      :disabled="disabled"
    />
    <button
      type="button"
      class="password-toggle"
      @click="visible = !visible"
      tabindex="-1"
      :title="visible ? 'Hide password' : 'Show password'"
    >
      <span v-if="visible" class="eye-icon">👁️‍🗨️</span>
      <span v-else class="eye-icon">👁️</span>
    </button>
  </div>
</template>

<script setup>
import { ref } from 'vue'

defineProps({
  modelValue: { type: String, default: '' },
  placeholder: { type: String, default: '' },
  required: { type: Boolean, default: false },
  minlength: { type: [Number, String], default: undefined },
  disabled: { type: Boolean, default: false },
})
defineEmits(['update:modelValue'])

const visible = ref(false)
</script>

<style scoped>
.password-input-wrapper {
  position: relative;
  display: flex;
  align-items: center;
}
.password-input {
  width: 100%;
  padding-right: 44px;
}
.password-toggle {
  position: absolute;
  right: 8px;
  top: 50%;
  transform: translateY(-50%);
  background: none;
  border: none;
  cursor: pointer;
  padding: 4px 6px;
  border-radius: 4px;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: background var(--transition);
  z-index: 1;
}
.password-toggle:hover {
  background: var(--bg);
}
.eye-icon {
  font-size: 1rem;
  line-height: 1;
  user-select: none;
}
</style>
