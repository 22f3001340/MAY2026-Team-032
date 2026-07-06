<template>
  <div class="auth-page">
    <div class="auth-card card">
      <div class="auth-header">
        <span class="auth-logo">📖</span>
        <h1 class="auth-title">LibStack</h1>
        <p class="auth-subtitle">Community Library Management Platform</p>
      </div>
      <form class="auth-form" @submit.prevent="handleLogin">
        <div v-if="error" class="auth-error">{{ error }}</div>
        <div class="form-group">
          <label class="form-label">Email</label>
          <input v-model="email" type="email" class="form-input" placeholder="Enter your email" required />
        </div>
        <div class="form-group">
          <label class="form-label">Password</label>
          <PasswordInput v-model="password" placeholder="Enter your password" :required="true" />
        </div>
        <button type="submit" class="btn btn-primary btn-lg auth-btn" :disabled="loading">
          {{ loading ? 'Signing in...' : 'Sign In' }}
        </button>
      </form>
      <div class="auth-footer">
        <p>Don't have an account? <router-link to="/register" class="auth-link">Register</router-link></p>
      </div>
      <div class="auth-demo">
        <p class="auth-demo-title">Demo Credentials</p>
        <div class="auth-demo-accounts">
          <button class="auth-demo-btn" @click="fillDemo('admin@library.com', 'admin123')">
            <span class="demo-role">Admin</span> admin@library.com / admin123
          </button>
          <button class="auth-demo-btn" @click="fillDemo('rahul@email.com', 'user123')">
            <span class="demo-role">Member</span> rahul@email.com / user123
          </button>
          <button class="auth-demo-btn" @click="fillDemo('priya@email.com', 'user123')">
            <span class="demo-role">Member</span> priya@email.com / user123
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from '../../stores/auth'
import PasswordInput from '../../components/common/PasswordInput.vue'

const auth = useAuthStore()
const router = useRouter()
const email = ref('')
const password = ref('')
const error = ref('')
const loading = ref(false)

function fillDemo(e, p) { email.value = e; password.value = p }

function handleLogin() {
  loading.value = true; error.value = ''
  setTimeout(() => {
    const result = auth.login(email.value, password.value)
    if (result.success) {
      router.push(result.user.role === 'admin' ? '/admin' : '/user')
    } else { error.value = result.message }
    loading.value = false
  }, 300)
}
</script>

<style scoped>
.auth-page {
  min-height: 100vh; display: flex; align-items: center; justify-content: center;
  background: linear-gradient(135deg, #1e3a5f 0%, #2563eb 100%); padding: 20px;
}
.auth-card { width: 100%; max-width: 420px; padding: 40px 32px; }
.auth-header { text-align: center; margin-bottom: 32px; }
.auth-logo { font-size: 2.5rem; display: block; margin-bottom: 12px; }
.auth-title { font-size: 1.5rem; font-weight: 700; margin-bottom: 4px; }
.auth-subtitle { color: var(--text-secondary); font-size: 0.85rem; }
.auth-form { display: flex; flex-direction: column; gap: 16px; }
.auth-btn { width: 100%; margin-top: 8px; }
.auth-error {
  background: var(--danger-light); color: var(--danger);
  padding: 10px 14px; border-radius: var(--radius); font-size: 0.85rem; text-align: center;
}
.auth-footer { text-align: center; margin-top: 20px; color: var(--text-secondary); font-size: 0.9rem; }
.auth-link { color: var(--primary); font-weight: 600; }
.auth-link:hover { text-decoration: underline; }
.auth-demo { margin-top: 24px; padding-top: 20px; border-top: 1px solid var(--border-light); }
.auth-demo-title {
  font-size: 0.75rem; color: var(--text-light); text-align: center;
  margin-bottom: 10px; text-transform: uppercase; letter-spacing: 0.05em;
}
.auth-demo-accounts { display: flex; flex-direction: column; gap: 6px; }
.auth-demo-btn {
  width: 100%; padding: 8px 12px; background: var(--bg); border: 1px solid var(--border);
  border-radius: var(--radius); font-size: 0.78rem; color: var(--text-secondary);
  text-align: left; transition: all var(--transition);
}
.auth-demo-btn:hover { background: var(--primary-light); border-color: var(--primary); color: var(--primary); }
.demo-role { font-weight: 700; color: var(--text); margin-right: 6px; }
</style>
