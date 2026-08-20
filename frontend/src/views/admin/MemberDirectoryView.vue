<template>
  <div class="page-container">
    <div class="page-header">
      <div>
        <h2 class="page-title">Member Directory</h2>
        <p class="page-subtitle">Manage library members and view their borrowing activity</p>
      </div>
      <button class="btn btn-primary" @click="openRegister">
        <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"><path d="M12 5v14M5 12h14" /></svg>
        Register Member
      </button>
    </div>

    <div class="stat-chips">
      <div class="stat-chip">
        <span class="stat-chip-value">{{ auth.allMembers.length }}</span>
        <span class="stat-chip-label">Total members</span>
      </div>
      <div class="stat-chip">
        <span class="stat-chip-value">{{ activeBorrowerCount }}</span>
        <span class="stat-chip-label">With active loans</span>
      </div>
      <div class="stat-chip">
        <span class="stat-chip-value">{{ totalActiveLoans }}</span>
        <span class="stat-chip-label">Active loans</span>
      </div>
    </div>

    <div class="toolbar">
      <div class="search-box">
        <svg class="search-icon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8" /><path d="M21 21l-4.35-4.35" /></svg>
        <input v-model="search" type="text" class="search-input" placeholder="Search by name, email, member code…" />
        <button v-if="search" class="search-clear" @click="search = ''">✕</button>
      </div>
      <div class="filter-tabs">
        <button class="filter-tab" :class="{ active: filter === 'all' }" @click="filter = 'all'">All</button>
        <button class="filter-tab" :class="{ active: filter === 'borrowing' }" @click="filter = 'borrowing'">Borrowing</button>
        <button class="filter-tab" :class="{ active: filter === 'idle' }" @click="filter = 'idle'">Idle</button>
      </div>
    </div>

    <div v-if="filteredMembers.length === 0" class="card empty-card">
      <div class="empty-state">
        <div class="empty-state-icon">👤</div>
        <p class="empty-state-text">No members found</p>
        <p class="empty-state-sub">Try adjusting your search or register a new member.</p>
      </div>
    </div>

    <div v-else class="members-grid">
      <div v-for="member in filteredMembers" :key="member.id" class="member-card card">
        <div class="member-card-top">
          <div class="avatar" :style="{ background: avatarColor(member) }">{{ initials(member.name) }}</div>
          <div class="member-main">
            <h4 class="member-name">{{ member.name }}</h4>
            <span class="member-code">{{ member.memberCode }}</span>
          </div>
          <span
            class="member-status"
            :class="getActiveCount(member.id) > 0 ? 'status-active' : 'status-idle'"
            :title="getActiveCount(member.id) > 0 ? 'Has active loans' : 'No active loans'"
          ></span>
        </div>

        <div class="member-contact">
          <span class="contact-ico">✉</span>
          <span>{{ member.email }}</span>
        </div>
        <div class="member-contact">
          <span class="contact-ico">📞</span>
          <span>{{ member.contact || 'No contact number' }}</span>
        </div>

        <div class="member-stats">
          <div class="member-stat">
            <strong :class="{ 'stat-hot': getActiveCount(member.id) > 0 }">{{ getActiveCount(member.id) }}</strong>
            <span>Active loans</span>
          </div>
          <div class="member-stat-divider"></div>
          <div class="member-stat">
            <strong>{{ getTotalCount(member.id) }}</strong>
            <span>Total loans</span>
          </div>
        </div>

        <div class="member-card-foot">
          <span class="badge" :class="getActiveCount(member.id) > 0 ? 'badge-info' : 'badge-primary'">
            {{ getActiveCount(member.id) > 0 ? 'Currently borrowing' : 'Member' }}
          </span>
        </div>
      </div>
    </div>

    <Modal v-if="showRegisterModal" title="Register New Member" @close="closeRegister">
      <form @submit.prevent="handleRegister" class="modal-form">
        <div v-if="regMessage" class="alert" :class="regSuccess ? 'alert-success' : 'alert-danger'">{{ regMessage }}</div>
        <div class="form-row">
          <div class="form-group">
            <label class="form-label">Full Name *</label>
            <input v-model="regForm.name" class="form-input" required placeholder="Enter member's full name" />
          </div>
          <div class="form-group">
            <label class="form-label">Email *</label>
            <input v-model="regForm.email" type="email" class="form-input" required placeholder="Enter email address" />
          </div>
        </div>
        <div class="form-row">
          <div class="form-group">
            <label class="form-label">Contact Number *</label>
            <input v-model="regForm.contact" type="tel" class="form-input" required placeholder="Enter contact number" />
          </div>
          <div class="form-group">
            <label class="form-label">Password</label>
            <PasswordInput v-model="regForm.password" placeholder="Default: Member@123" />
          </div>
        </div>
        <div class="modal-actions">
          <button type="button" class="btn btn-outline" @click="closeRegister">Cancel</button>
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

const search = ref('')
const filter = ref('all')
const showRegisterModal = ref(false)
const regMessage = ref('')
const regSuccess = ref(false)

const regForm = reactive({ name: '', email: '', contact: '', password: '' })

const activeBorrowerCount = computed(() => auth.allMembers.filter(m => getActiveCount(m.id) > 0).length)
const totalActiveLoans = computed(() => auth.allMembers.reduce((sum, m) => sum + getActiveCount(m.id), 0))

const filteredMembers = computed(() => {
  let list = auth.allMembers
  if (filter.value === 'borrowing') list = list.filter(m => getActiveCount(m.id) > 0)
  if (filter.value === 'idle') list = list.filter(m => getActiveCount(m.id) === 0)
  const q = search.value.toLowerCase().trim()
  if (q) {
    list = list.filter(m =>
      m.name.toLowerCase().includes(q) || m.email.toLowerCase().includes(q) || m.memberCode.toLowerCase().includes(q)
    )
  }
  return [...list].sort((a, b) => a.name.localeCompare(b.name))
})

function initials(name) {
  return (name || '?').split(' ').map(n => n[0]).join('').toUpperCase().slice(0, 2)
}

function avatarColor(member) {
  const palette = ['#2563eb', '#7c3aed', '#0891b2', '#16a34a', '#d97706', '#dc2626']
  let hash = 0
  const seed = member?.memberCode || member?.name || '?'
  for (let i = 0; i < seed.length; i++) hash = (hash * 31 + seed.charCodeAt(i)) >>> 0
  return palette[hash % palette.length]
}

function getActiveCount(id) { return borrowStore.getActiveRecords(id).length }
function getTotalCount(id) { return borrowStore.getMemberRecords(id).length }

function openRegister() {
  regMessage.value = ''
  regSuccess.value = false
  showRegisterModal.value = true
}

function closeRegister() {
  showRegisterModal.value = false
  regMessage.value = ''
  Object.assign(regForm, { name: '', email: '', contact: '', password: '' })
}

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
    setTimeout(() => { closeRegister() }, 900)
  } else {
    regMessage.value = res.message || 'Registration failed'
    regSuccess.value = false
  }
}
</script>

<style scoped>
.page-subtitle { font-size: 0.9rem; color: var(--text-light); margin-top: 4px; }

.stat-chips { display: flex; gap: 12px; flex-wrap: wrap; margin-bottom: 20px; }
.stat-chip {
  flex: 1; min-width: 150px;
  display: flex; flex-direction: column; gap: 2px;
  padding: 14px 18px; border-radius: var(--radius-md);
  background: var(--bg-card); border: 1px solid var(--border);
  box-shadow: var(--shadow-sm);
}
.stat-chip-value { font-size: 1.5rem; font-weight: 800; color: var(--primary); line-height: 1.1; }
.stat-chip-label { font-size: 0.78rem; color: var(--text-secondary); }

.toolbar { display: flex; gap: 12px; margin-bottom: 18px; flex-wrap: wrap; align-items: center; }
.search-box { position: relative; flex: 1; min-width: 280px; }
.search-icon { position: absolute; left: 14px; top: 50%; transform: translateY(-50%); color: var(--text-light); }
.search-input {
  width: 100%; padding: 11px 42px;
  border: 1px solid var(--border); border-radius: var(--radius-md);
  font-size: 0.9rem; background: var(--bg-card); color: var(--text);
  transition: border-color var(--transition), box-shadow var(--transition);
}
.search-input:focus { outline: none; border-color: var(--primary); box-shadow: 0 0 0 3px var(--primary-light); }
.search-clear {
  position: absolute; right: 10px; top: 50%; transform: translateY(-50%);
  background: var(--bg); color: var(--text-light); width: 24px; height: 24px;
  border-radius: 50%; font-size: 0.7rem;
}
.search-clear:hover { color: var(--text); }

.filter-tabs { display: flex; gap: 4px; background: var(--bg); border-radius: var(--radius); padding: 3px; }
.filter-tab {
  padding: 6px 14px; border-radius: var(--radius-sm);
  font-size: 0.82rem; font-weight: 500;
  color: var(--text-secondary); background: transparent;
  transition: all var(--transition);
}
.filter-tab:hover { color: var(--text); }
.filter-tab.active { background: var(--bg-card); color: var(--primary); box-shadow: var(--shadow-sm); }

.empty-card { padding: 8px; }

.members-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 16px; }
.member-card {
  padding: 18px; display: flex; flex-direction: column; gap: 10px;
  transition: all var(--transition);
}
.member-card:hover { transform: translateY(-3px); box-shadow: var(--shadow-md); }
.member-card-top { display: flex; align-items: center; gap: 12px; }
.avatar {
  width: 46px; height: 46px; border-radius: 50%; flex-shrink: 0;
  color: #fff; display: flex; align-items: center; justify-content: center;
  font-weight: 700; font-size: 0.9rem;
}
.member-main { flex: 1; min-width: 0; }
.member-name { font-size: 0.95rem; font-weight: 700; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }
.member-code { font-size: 0.72rem; color: var(--primary); font-weight: 600; font-family: monospace; }
.member-status { width: 10px; height: 10px; border-radius: 50%; flex-shrink: 0; }
.status-active { background: var(--success); box-shadow: 0 0 0 3px var(--success-light); }
.status-idle { background: var(--text-light); box-shadow: 0 0 0 3px var(--bg); }

.member-contact {
  display: flex; align-items: center; gap: 8px;
  font-size: 0.8rem; color: var(--text-secondary);
  white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
}
.contact-ico { flex-shrink: 0; font-size: 0.9rem; }

.member-stats {
  display: flex; align-items: center; gap: 16px;
  padding: 12px 0; border-top: 1px solid var(--border-light); border-bottom: 1px solid var(--border-light);
}
.member-stat { display: flex; flex-direction: column; gap: 1px; }
.member-stat strong { font-size: 1.1rem; font-weight: 800; color: var(--text); }
.member-stat strong.stat-hot { color: var(--primary); }
.member-stat span { font-size: 0.7rem; color: var(--text-light); }
.member-stat-divider { flex: 1; height: 1px; background: var(--border-light); }

.member-card-foot { display: flex; align-items: center; justify-content: space-between; }

.modal-form { display: flex; flex-direction: column; gap: 16px; }
.form-row { display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }
.modal-actions { display: flex; justify-content: flex-end; gap: 8px; margin-top: 8px; }
.alert { padding: 10px 14px; border-radius: var(--radius); font-size: 0.85rem; text-align: center; }
.alert-success { background: var(--success-light); color: var(--success); }
.alert-danger { background: var(--danger-light); color: var(--danger); }

@media (max-width: 600px) {
  .form-row { grid-template-columns: 1fr; }
  .stat-chips { flex-direction: column; }
}
</style>