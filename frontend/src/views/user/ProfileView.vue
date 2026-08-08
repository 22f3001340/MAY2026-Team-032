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

      <div class="card profile-form-card">
        <h3 class="form-title">Edit Profile</h3>
        <form @submit.prevent="handleUpdate" class="profile-form">
          <div v-if="message" class="alert" :class="success ? 'alert-success' : 'alert-danger'">{{ message }}</div>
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
            <input v-model="form.contact" class="form-input" />
          </div>
          <div class="form-group">
            <label class="form-label">New Password (leave blank to keep current)</label>
            <PasswordInput v-model="form.password" :minlength="6" />
          </div>
          <button type="submit" class="btn btn-primary">Save Changes</button>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed } from 'vue'
import { useAuthStore } from '../../stores/auth'
import { useBorrowStore } from '../../stores/borrows'
import PasswordInput from '../../components/common/PasswordInput.vue'
import { useLookupHelpers } from '../../composables/useLookupHelpers'

const auth = useAuthStore()
const borrowStore = useBorrowStore()
const { getMemberName } = useLookupHelpers()

const form = reactive({
  name: auth.currentUser?.name || '',
  email: auth.currentUser?.email || '',
  contact: auth.currentUser?.contact || '',
  password: '',
})
const message = ref('')
const success = ref(false)

const initials = computed(() => auth.currentUser?.name?.split(' ').map(n => n[0]).join('').toUpperCase().slice(0, 2) || '')
const activeCount = computed(() => borrowStore.getActiveRecords(auth.currentUser?.id).length)
const totalCount = computed(() => borrowStore.getMemberRecords(auth.currentUser?.id).length)
const totalFines = computed(() => 'Rs.' + borrowStore.getMemberRecords(auth.currentUser?.id).reduce((s, r) => s + (r.fineAmount || 0), 0))

function handleUpdate() {
  const data = { name: form.name, contact: form.contact }
  if (form.password) data.password = form.password
  auth.updateProfile(data)
  message.value = 'Profile updated successfully!'
  success.value = true
  form.password = ''
}
</script>

<style scoped>
.profile-grid { display: grid; grid-template-columns: 300px 1fr; gap: 20px; align-items: start; }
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
.alert { padding: 10px 14px; border-radius: var(--radius); font-size: 0.85rem; text-align: center; }
.alert-success { background: var(--success-light); color: var(--success); }
.alert-danger { background: var(--danger-light); color: var(--danger); }
@media (max-width: 768px) { .profile-grid { grid-template-columns: 1fr; } }
</style>
