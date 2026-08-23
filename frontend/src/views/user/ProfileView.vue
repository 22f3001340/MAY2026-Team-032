<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">My Profile</h2>
    </div>
    <div class="profile-grid">
      <div class="card profile-card">
        <div class="profile-avatar">{{ initials }}</div>
        <h2 class="profile-name">{{ auth.currentUser?.name }}</h2>
        <span class="member-code-badge">{{ auth.currentUser?.memberCode }}</span>
        <span class="badge badge-primary" style="margin-top: 8px;">Member</span>
        <div class="profile-stats">
          <div><span class="stat-val">{{ activeCount }}</span><span class="stat-label">Active</span></div>
          <div><span class="stat-val">{{ totalCount }}</span><span class="stat-label">Total</span></div>
          <div><span class="stat-val">{{ totalFines }}</span><span class="stat-label">Fines</span></div>
        </div>
      </div>

      <div class="profile-right">
        <!-- Edit Profile Card -->
        <div class="card profile-form-card">
          <h3 class="form-title">Edit Profile</h3>
          <form @submit.prevent="handleUpdate" class="profile-form">
            <div v-if="profileMsg" class="alert" :class="profileSuccess ? 'alert-success' : 'alert-danger'">{{ profileMsg }}</div>
            <div class="form-group">
              <label class="form-label">Full Name</label>
              <input v-model="form.name" class="form-input" required />
            </div>
            <div class="form-group">
              <label class="form-label">Email</label>
              <input v-model="form.email" type="email" class="form-input" disabled />
            </div>
            <div class="form-group">
              <label class="form-label">Contact Number</label>
              <input v-model="form.contact" class="form-input" placeholder="e.g. +91 9876543210" />
            </div>
            <button type="submit" class="btn btn-primary" :disabled="isSaving">
              {{ isSaving ? 'Saving...' : 'Save Changes' }}
            </button>
          </form>
        </div>

        <!-- Change Password Card (Item #5) -->
        <div class="card profile-form-card" style="margin-top: 20px;">
          <h3 class="form-title">🔑 Change Password</h3>
          <form @submit.prevent="handlePasswordChange" class="profile-form">
            <div v-if="pwMsg" class="alert" :class="pwSuccess ? 'alert-success' : 'alert-danger'">{{ pwMsg }}</div>
            <div class="form-group">
              <label class="form-label">New Password</label>
              <PasswordInput v-model="pw.new_password" placeholder="Min 8 chars + special char" />
            </div>
            <div class="form-group">
              <label class="form-label">Confirm New Password</label>
              <PasswordInput v-model="pw.confirm" placeholder="Re-enter new password" />
            </div>
            <button type="submit" class="btn btn-warning" :disabled="isChangingPw">
              {{ isChangingPw ? 'Updating...' : '🔑 Update Password' }}
            </button>
          </form>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed } from 'vue'
import { useAuthStore } from '../../stores/auth'
import { useBorrowStore } from '../../stores/borrows'
import PasswordInput from '../../components/common/PasswordInput.vue'

const auth = useAuthStore()
const borrowStore = useBorrowStore()

const form = reactive({
  name: auth.currentUser?.name || '',
  email: auth.currentUser?.email || '',
  contact: auth.currentUser?.contact || '',
})
const profileMsg = ref('')
const profileSuccess = ref(false)
const isSaving = ref(false)

const pw = reactive({ new_password: '', confirm: '' })
const pwMsg = ref('')
const pwSuccess = ref(false)
const isChangingPw = ref(false)

const initials = computed(() => auth.currentUser?.name?.split(' ').map(n => n[0]).join('').toUpperCase().slice(0, 2) || '')
const activeCount = computed(() => borrowStore.getActiveRecords(auth.currentUser?.id).length)
const totalCount = computed(() => borrowStore.getMemberRecords(auth.currentUser?.id).length)
const totalFines = computed(() => 'Rs.' + borrowStore.getMemberRecords(auth.currentUser?.id).reduce((s, r) => s + (r.fineAmount || 0), 0))

async function handleUpdate() {
  isSaving.value = true
  profileMsg.value = ''
  const result = await auth.updateProfile({ name: form.name, contact: form.contact })
  isSaving.value = false
  if (result?.success !== false) {
    profileMsg.value = 'Profile updated successfully!'
    profileSuccess.value = true
  } else {
    profileMsg.value = result.message || 'Failed to update profile'
    profileSuccess.value = false
  }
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
.profile-grid { display: grid; grid-template-columns: 300px 1fr; gap: 20px; align-items: start; }
.profile-right { display: flex; flex-direction: column; }
.profile-card { padding: 32px 24px; text-align: center; }
.profile-avatar {
  width: 80px; height: 80px; border-radius: 50%;
  background: var(--primary); color: #fff;
  display: flex; align-items: center; justify-content: center;
  font-weight: 700; font-size: 1.5rem; margin: 0 auto 12px;
}
.profile-name { font-size: 1.2rem; font-weight: 700; }
.member-code-badge {
  display: inline-block; margin-top: 4px;
  padding: 2px 12px; background: var(--bg); border-radius: 20px;
  font-size: 0.8rem; font-weight: 600; color: var(--text-secondary);
}
.profile-stats {
  display: flex; justify-content: center; gap: 24px; margin-top: 20px;
  padding-top: 16px; border-top: 1px solid var(--border-light);
}
.profile-stats div { text-align: center; }
.stat-val { display: block; font-size: 1.2rem; font-weight: 700; color: var(--primary); }
.stat-label { display: block; font-size: 0.72rem; color: var(--text-light); text-transform: uppercase; }
.profile-form-card { padding: 24px; }
.form-title { font-size: 1.1rem; font-weight: 600; margin-bottom: 20px; }
.profile-form { display: flex; flex-direction: column; gap: 16px; }
.alert { padding: 10px 14px; border-radius: var(--radius); font-size: 0.85rem; }
.alert-success { background: var(--success-light); color: var(--success); }
.alert-danger { background: var(--danger-light); color: var(--danger); }
@media (max-width: 768px) { .profile-grid { grid-template-columns: 1fr; } }
</style>
