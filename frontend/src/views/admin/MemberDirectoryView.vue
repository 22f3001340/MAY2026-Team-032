<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">Member Directory</h2>
      <button class="btn btn-primary" @click="showRegisterModal = true">+ Register Member</button>
    </div>

    <div class="toolbar">
      <input v-model="search" type="text" class="form-input toolbar-search" placeholder="Search by name, email, member code..." />
    </div>

    <div class="card">
      <div class="table-container">
        <table>
          <thead>
            <tr>
              <th>Member Code</th>
              <th>Name</th>
              <th>Email</th>
              <th>Contact</th>
              <th>Joined</th>
              <th>Active Borrows</th>
              <th>Total Borrows</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="member in filteredMembers" :key="member.id">
              <td><code class="member-code">{{ member.memberCode }}</code></td>
              <td>
                <div class="member-cell">
                  <div class="member-avatar">{{ member.name[0] }}</div>
                  <span class="font-medium">{{ member.name }}</span>
                </div>
              </td>
              <td>{{ member.email }}</td>
              <td>{{ member.contact || '—' }}</td>
              <td>{{ member.joinDate }}</td>
              <td><span class="badge badge-info">{{ getActiveCount(member.id) }}</span></td>
              <td><span class="badge badge-primary">{{ getTotalCount(member.id) }}</span></td>
            </tr>
            <tr v-if="filteredMembers.length === 0">
              <td colspan="7"><div class="empty-state"><p class="empty-state-text">No members found</p></div></td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>

    <!-- Register Member Modal -->
    <Modal v-if="showRegisterModal" title="Register New Member" @close="showRegisterModal = false">
      <form @submit.prevent="handleRegister" class="modal-form">
        <div v-if="regMessage" class="alert" :class="regSuccess ? 'alert-success' : 'alert-danger'">{{ regMessage }}</div>
        <div class="form-group">
          <label class="form-label">Full Name *</label>
          <input v-model="regForm.name" class="form-input" required placeholder="Enter member's full name" />
        </div>
        <div class="form-group">
          <label class="form-label">Email *</label>
          <input v-model="regForm.email" type="email" class="form-input" required placeholder="Enter email address" />
        </div>
        <div class="form-group">
          <label class="form-label">Contact Number *</label>
          <input v-model="regForm.contact" type="tel" class="form-input" required placeholder="Enter contact number" />
        </div>
        <div class="form-group">
          <label class="form-label">Password</label>
          <PasswordInput v-model="regForm.password" placeholder="Default: Member@123" />
        </div>
        <div class="modal-actions">
          <button type="button" class="btn btn-outline" @click="showRegisterModal = false">Cancel</button>
          <button type="submit" class="btn btn-primary">Save Member</button>
        </div>
      </form>
    </Modal>
  </div>
</template>

<script setup>
import { ref, computed, reactive } from 'vue'
import Modal from '../../components/common/Modal.vue'
import PasswordInput from '../../components/common/PasswordInput.vue'
import { useAuthStore } from '../../stores/auth'
import { useBorrowStore } from '../../stores/borrows'
import { useLookupHelpers } from '../../composables/useLookupHelpers'

const auth = useAuthStore()
const borrowStore = useBorrowStore()
const { getActiveCount: getLookupActiveCount, getTotalCount: getLookupTotalCount } = useLookupHelpers()

const search = ref('')
const showRegisterModal = ref(false)
const regMessage = ref('')
const regSuccess = ref(false)

const regForm = reactive({ name: '', email: '', contact: '', password: 'Member@123' })

const filteredMembers = computed(() => {
  const q = search.value.toLowerCase()
  return auth.allMembers.filter(m =>
    m.name.toLowerCase().includes(q) || m.email.toLowerCase().includes(q) || m.memberCode.toLowerCase().includes(q)
  )
})

function getActiveCount(id) { return borrowStore.getActiveRecords(id).length }
function getTotalCount(id) { return borrowStore.getMemberRecords(id).length }

async function handleRegister() {
  regMessage.value = ''
  if (auth.allMembers.find(m => m.email === regForm.email)) {
    regMessage.value = 'A member with this email already exists!'
    regSuccess.value = false
    return
  }
  const res = await auth.registerMember(regForm)
  if (res.success) {
    regMessage.value = `Member registered! Code: ${res.member.memberCode}`
    regSuccess.value = true
    setTimeout(() => {
      showRegisterModal.value = false
      regMessage.value = ''
      Object.assign(regForm, { name: '', email: '', contact: '', password: 'Member@123' })
    }, 800)
  } else {
    regMessage.value = res.message || 'Registration failed'
    regSuccess.value = false
  }
}
</script>

<style scoped>
.toolbar { margin-bottom: 16px; }
.toolbar-search { width: 100%; max-width: 400px; }
.member-cell { display: flex; align-items: center; gap: 10px; }
.member-avatar {
  width: 34px; height: 34px; border-radius: 50%;
  background: var(--primary); color: #fff;
  display: flex; align-items: center; justify-content: center;
  font-weight: 700; font-size: 0.8rem;
}
.member-code { background: var(--bg); padding: 2px 8px; border-radius: 4px; font-size: 0.8rem; }
.font-medium { font-weight: 500; }
.modal-form { display: flex; flex-direction: column; gap: 16px; }
.modal-actions { display: flex; justify-content: flex-end; gap: 8px; margin-top: 8px; }
.alert { padding: 10px 14px; border-radius: var(--radius); font-size: 0.85rem; text-align: center; }
.alert-success { background: var(--success-light); color: var(--success); }
.alert-danger { background: var(--danger-light); color: var(--danger); }
</style>
