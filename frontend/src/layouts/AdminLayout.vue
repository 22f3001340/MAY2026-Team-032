<template>
  <div class="layout">
    <Sidebar :links="adminLinks" title="LibStack Admin">
      <template #footer>
        <button class="sidebar-action" @click="openChangePassword">
          <span class="sidebar-link-icon">🔑</span>
          <span class="sidebar-link-label">Change Password</span>
        </button>
      </template>
    </Sidebar>
    <div class="layout-main">
      <Navbar />
      <main class="layout-content">
        <router-view />
      </main>
    </div>

    <Modal v-if="showPwModal" title="🔑 Change Password" @close="closeChangePassword">
      <form @submit.prevent="handlePasswordChange" class="pw-form">
        <div v-if="pwMsg" class="alert" :class="pwSuccess ? 'alert-success' : 'alert-danger'">{{ pwMsg }}</div>
        <div class="form-group">
          <label class="form-label">New Password</label>
          <PasswordInput v-model="pw.new_password" placeholder="Min 8 chars + special char" />
        </div>
        <div class="form-group">
          <label class="form-label">Confirm New Password</label>
          <PasswordInput v-model="pw.confirm" placeholder="Re-enter new password" />
        </div>
        <div class="pw-actions">
          <button type="button" class="btn btn-ghost" @click="closeChangePassword">Cancel</button>
          <button type="submit" class="btn btn-warning" :disabled="isChangingPw">
            {{ isChangingPw ? 'Updating...' : '🔑 Update Password' }}
          </button>
        </div>
      </form>
    </Modal>
  </div>
</template>

<script setup>
import { reactive, ref } from 'vue'
import Sidebar from '../components/common/Sidebar.vue'
import Navbar from '../components/common/Navbar.vue'
import Modal from '../components/common/Modal.vue'
import PasswordInput from '../components/common/PasswordInput.vue'
import { useAuthStore } from '../stores/auth'

const auth = useAuthStore()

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

const showPwModal = ref(false)
const pw = reactive({ new_password: '', confirm: '' })
const pwMsg = ref('')
const pwSuccess = ref(false)
const isChangingPw = ref(false)

function openChangePassword() {
  pw.new_password = ''
  pw.confirm = ''
  pwMsg.value = ''
  pwSuccess.value = false
  showPwModal.value = true
}

function closeChangePassword() {
  showPwModal.value = false
}

async function handlePasswordChange() {
  pwMsg.value = ''
  if (!pw.new_password || !pw.confirm) {
    pwMsg.value = 'Both password fields are required.'; pwSuccess.value = false; return
  }
  if (pw.new_password !== pw.confirm) {
    pwMsg.value = 'New passwords do not match.'; pwSuccess.value = false; return
  }
  if (pw.new_password.length < 8 || !/[!@#$%^&*(),.?":{}|<>]/.test(pw.new_password)) {
    pwMsg.value = 'Password must be at least 8 chars and contain a special character.'; pwSuccess.value = false; return
  }
  isChangingPw.value = true
  const result = await auth.changePassword(null, pw.new_password)
  isChangingPw.value = false
  if (result.success) {
    pwMsg.value = 'Password changed successfully! 🎉'; pwSuccess.value = true
    pw.new_password = ''; pw.confirm = ''
  } else {
    pwMsg.value = result.message || 'Failed to change password'; pwSuccess.value = false
  }
}
</script>

<style scoped>
.layout { display: flex; min-height: 100vh; }
.layout-main {
  flex: 1; margin-left: var(--sidebar-width);
  display: flex; flex-direction: column; min-height: 100vh;
}
.layout-content { flex: 1; padding-top: var(--navbar-height); }

.sidebar-action {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px 14px;
  border-radius: var(--radius);
  width: 100%;
  background: transparent;
  border: none;
  color: var(--text-sidebar);
  transition: all var(--transition);
  font-size: 0.9rem;
  font-weight: 500;
  cursor: pointer;
  font-family: inherit;
}
.sidebar-action:hover {
  background: var(--bg-sidebar-hover);
  color: #fff;
}

.pw-form { display: flex; flex-direction: column; gap: 16px; }
.pw-actions { display: flex; justify-content: flex-end; gap: 8px; }
.pw-form .alert { padding: 10px 14px; border-radius: var(--radius); font-size: 0.85rem; text-align: center; }
.pw-form .alert-success { background: var(--success-light); color: var(--success); }
.pw-form .alert-danger { background: var(--danger-light); color: var(--danger); }
</style>