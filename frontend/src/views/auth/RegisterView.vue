<template>
  <div class="auth-page">
    <div class="auth-card card">
      <div class="auth-header">
        <span class="auth-logo">📖</span>
        <h1 class="auth-title">Join LibStack</h1>
        <p class="auth-subtitle">Create your member account</p>
      </div>
      <form class="auth-form" @submit.prevent="handleRegister">
        <div v-if="error" class="auth-error">{{ error }}</div>
        <div v-if="success" class="auth-success">{{ success }}</div>
        <div class="form-group">
          <label class="form-label">Full Name</label>
          <input v-model="form.name" type="text" class="form-input" placeholder="Enter your name" required />
        </div>
        <div class="form-group">
          <label class="form-label">Email</label>
          <input v-model="form.email" type="email" class="form-input" placeholder="Enter your email" required />
        </div>
        <div class="form-group">
          <label class="form-label">Contact Number</label>
          <input v-model="form.contact" type="tel" class="form-input" placeholder="Enter phone number" />
        </div>
        <div class="form-group">
          <label class="form-label">Password</label>
          <PasswordInput v-model="form.password" placeholder="Create a password" :required="true" :minlength="8" />
          <small style="color: var(--text-secondary); font-size: 0.75rem;">Must be 8+ chars & include a special char (!@#$%).</small>
        </div>
        <div class="form-group">
          <label class="form-label">Confirm Password</label>
          <PasswordInput v-model="form.confirmPassword" placeholder="Confirm password" :required="true" />
        </div>
        <button type="submit" class="btn btn-primary btn-lg auth-btn">Create Account</button>
      </form>
      <div class="auth-footer">
        <p>Already have an account? <router-link to="/login" class="auth-link">Sign In</router-link></p>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../../stores/auth'
import PasswordInput from '../../components/common/PasswordInput.vue'

const auth = useAuthStore()
const router = useRouter()
const form = reactive({ name: '', email: '', contact: '', password: '', confirmPassword: '' })
const error = ref('')
const success = ref('')

async function handleRegister() {
  error.value = ''; success.value = ''
  if (form.password !== form.confirmPassword) { error.value = 'Passwords do not match'; return }
  try {
    const result = await auth.register(form)
    if (result.success) {
      success.value = 'Account created! Redirecting to login...'
      setTimeout(() => router.push('/login'), 1500)
    } else { error.value = result.message || 'Registration failed' }
  } catch (e) {
    error.value = 'An error occurred during registration'
  }
}
</script>

<style scoped>
.auth-page {
  min-height: 100vh; display: flex; align-items: center; justify-content: center;
  background: linear-gradient(135deg, #1e3a5f 0%, #2563eb 100%); padding: 20px;
}
.auth-card { width: 100%; max-width: 420px; padding: 40px 32px; }
.auth-header { text-align: center; margin-bottom: 28px; }
.auth-logo { font-size: 2.5rem; display: block; margin-bottom: 12px; }
.auth-title { font-size: 1.5rem; font-weight: 700; margin-bottom: 4px; }
.auth-subtitle { color: var(--text-secondary); font-size: 0.9rem; }
.auth-form { display: flex; flex-direction: column; gap: 14px; }
.auth-btn { width: 100%; margin-top: 8px; }
.auth-error {
  background: var(--danger-light); color: var(--danger);
  padding: 10px 14px; border-radius: var(--radius); font-size: 0.85rem; text-align: center;
}
.auth-success {
  background: var(--success-light); color: var(--success);
  padding: 10px 14px; border-radius: var(--radius); font-size: 0.85rem; text-align: center;
}
.auth-footer { text-align: center; margin-top: 20px; color: var(--text-secondary); font-size: 0.9rem; }
.auth-link { color: var(--primary); font-weight: 600; }
.auth-link:hover { text-decoration: underline; }
</style>
