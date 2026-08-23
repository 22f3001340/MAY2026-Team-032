<template>
  <div class="page-container">
    <div v-if="toast" class="toast" @click="toast = ''">
      <span class="toast-icon">✅</span> {{ toast }}
    </div>

    <div class="page-header">
      <div>
        <h2 class="page-title">Reminders</h2>
        <p class="page-subtitle">Track due loans and send reminders to members</p>
      </div>
    </div>

    <div class="stat-chips">
      <div class="stat-chip">
        <span class="stat-chip-value">{{ allActiveRecords.length }}</span>
        <span class="stat-chip-label">Active loans</span>
      </div>
      <div class="stat-chip">
        <span class="stat-chip-value">{{ dueSoonCount }}</span>
        <span class="stat-chip-label">Due soon</span>
      </div>
      <div class="stat-chip">
        <span class="stat-chip-value">{{ overdueCount }}</span>
        <span class="stat-chip-label">Overdue</span>
      </div>
    </div>

    <div class="toolbar">
      <div class="search-box">
        <svg class="search-icon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8" /><path d="M21 21l-4.35-4.35" /></svg>
        <input v-model="search" type="text" class="search-input" placeholder="Search by book title or member name…" />
        <button v-if="search" class="search-clear" @click="search = ''">✕</button>
      </div>
      <div class="filter-tabs">
        <button class="filter-tab" :class="{ active: statusFilter === 'all' }" @click="statusFilter = 'all'">All</button>
        <button class="filter-tab" :class="{ active: statusFilter === 'overdue' }" @click="statusFilter = 'overdue'">
          Overdue <span v-if="overdueCount > 0" class="filter-count">{{ overdueCount }}</span>
        </button>
        <button class="filter-tab" :class="{ active: statusFilter === 'active' }" @click="statusFilter = 'active'">Active</button>
      </div>
    </div>

    <div v-if="filteredRecords.length === 0" class="card empty-card">
      <div class="empty-state">
        <div class="empty-state-icon">🔔</div>
        <p class="empty-state-text">No loans found</p>
        <p class="empty-state-sub">{{ search || statusFilter !== 'all' ? 'Try adjusting filters.' : 'All books are returned.' }}</p>
      </div>
    </div>

    <div v-else class="reminders-grid">
      <div
        v-for="record in filteredRecords"
        :key="record.id"
        class="reminder-card card"
        :class="{ 'card-overdue': isOverdue(record), 'card-due-soon': isDueSoon(record) && !isOverdue(record) }"
      >
        <div class="reminder-top">
          <div class="reminder-thumb" :style="{ background: bookColor(getBook(record.bookId)) }">
            <span class="reminder-thumb-letter">{{ getBookTitle(record.bookId)[0] }}</span>
          </div>
          <div class="reminder-main">
            <h4 class="reminder-title">{{ getBookTitle(record.bookId) }}</h4>
            <p class="reminder-code">{{ getBook(record.bookId)?.uniqueCode }}</p>
            <div class="reminder-member">
              <span class="member-avatar" :style="{ background: avatarColor(getMember(record.memberId)) }">{{ initials(getMemberName(record.memberId)) }}</span>
              <div>
                <span class="member-name">{{ getMemberName(record.memberId) }}</span>
                <span class="member-code">{{ getMemberCode(record.memberId) }}</span>
              </div>
            </div>
          </div>
        </div>

        <div class="reminder-progress">
          <div class="progress-track">
            <div
              class="progress-fill"
              :class="{ 'fill-danger': isOverdue(record), 'fill-warning': isDueSoon(record) && !isOverdue(record) }"
              :style="{ width: loanProgress(record) + '%' }"
            ></div>
          </div>
          <div class="progress-labels">
            <span>Issued {{ formatDate(record.issueDate) }}</span>
            <span class="progress-now">{{ loanProgress(record) }}%</span>
          </div>
        </div>

        <div class="reminder-foot">
          <div class="reminder-due">
            <span class="due-label">Due date</span>
            <strong class="due-date" :class="{ 'text-danger': isOverdue(record) }">{{ formatDate(record.dueDate) }}</strong>
            <span v-if="isOverdue(record)" class="badge badge-danger">Overdue {{ calculateDelay(record) }}d</span>
            <span v-else-if="isDueSoon(record)" class="badge badge-warning">Due soon</span>
            <span v-else class="badge badge-success">On track</span>
          </div>
          <div class="reminder-action">
            <span v-if="getLastReminder(record)" class="last-reminded">Last: {{ formatReminderTime(getLastReminder(record)) }}</span>
            <span v-else class="last-reminded never">Never reminded</span>
            <button
              class="btn btn-remind"
              :class="cooldowns[record.id] ? 'btn-outline' : 'btn-warning'"
              :disabled="cooldowns[record.id]"
              @click="sendReminder(record)"
            >
              <span v-if="cooldowns[record.id]">⏳ {{ cooldowns[record.id] }}s</span>
              <span v-else>🔔 Send Reminder</span>
            </button>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, reactive, onMounted, onUnmounted } from 'vue'
import { useBorrowStore } from '../../stores/borrows'
import { useNotificationStore } from '../../stores/notifications'
import { useLoanHelpers } from '../../composables/useLoanHelpers'
import { useLookupHelpers } from '../../composables/useLookupHelpers'
import { useDateFormatting } from '../../composables/useDateFormatting'

const borrowStore = useBorrowStore()
const notifStore = useNotificationStore()
const { isOverdue, isDueSoon } = useLoanHelpers()
const { getBook, getBookTitle, getMember, getMemberName, getMemberCode } = useLookupHelpers()
const { formatDate } = useDateFormatting()

const toast = ref('')
const search = ref('')
const statusFilter = ref('all')
const cooldowns = reactive({})
const intervals = []

const allActiveRecords = computed(() => borrowStore.getAllActiveRecords())

const overdueCount = computed(() => allActiveRecords.value.filter(r => isOverdue(r)).length)
const dueSoonCount = computed(() => allActiveRecords.value.filter(r => !isOverdue(r) && isDueSoon(r)).length)

const filteredRecords = computed(() => {
  let records = allActiveRecords.value

  if (statusFilter.value === 'overdue') {
    records = records.filter(r => isOverdue(r))
  } else if (statusFilter.value === 'active') {
    records = records.filter(r => !isOverdue(r))
  }

  if (search.value) {
    const q = search.value.toLowerCase()
    records = records.filter(r =>
      getBookTitle(r.bookId).toLowerCase().includes(q) ||
      getMemberName(r.memberId).toLowerCase().includes(q) ||
      getMemberCode(r.memberId).toLowerCase().includes(q)
    )
  }

  return records
})

onMounted(async () => {
  await borrowStore.fetchAllBorrows()

  const now = new Date()
  allActiveRecords.value.forEach(record => {
    const lastSentStr = getLastReminder(record)
    if (lastSentStr) {
      const diffSecs = Math.floor((now - new Date(lastSentStr)) / 1000)
      if (diffSecs < 60) {
        cooldowns[record.id] = 60 - diffSecs
        startCooldownInterval(record.id)
      }
    }
  })
})

onUnmounted(() => {
  intervals.forEach(id => clearInterval(id))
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

function bookColor(book) {
  if (book?.coverColor) return book.coverColor
  const palette = ['#2563eb', '#7c3aed', '#0891b2', '#16a34a', '#d97706', '#dc2626', '#8b5cf6', '#db2777']
  let hash = 0
  const seed = book?.title || book?.uniqueCode || '?'
  for (let i = 0; i < seed.length; i++) hash = (hash * 31 + seed.charCodeAt(i)) >>> 0
  return palette[hash % palette.length]
}

function calculateDelay(record) {
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  const due = new Date(record.dueDate)
  due.setHours(0, 0, 0, 0)
  return Math.max(1, Math.round((today - due) / (1000 * 60 * 60 * 24)))
}

function loanProgress(record) {
  const total = 14
  const issued = new Date(record.issueDate)
  const due = new Date(record.dueDate)
  const now = new Date()
  const span = due - issued
  if (span <= 0) return 100
  const elapsed = now - issued
  return Math.min(100, Math.max(4, Math.round((elapsed / span) * 100)))
}

function getLastReminder(record) { return notifStore.getLastReminderTime(record.memberId, record.bookId) }

function formatReminderTime(isoString) {
  if (!isoString) return ''
  const date = new Date(isoString)
  const now = new Date()
  const diffMs = now - date
  const diffSecs = Math.floor(diffMs / 1000)
  if (diffSecs < 60) return 'Just now'
  const diffMins = Math.floor(diffSecs / 60)
  if (diffMins < 60) return `${diffMins}m ago`
  const diffHours = Math.floor(diffMins / 60)
  if (diffHours < 24) return `${diffHours}h ago`
  return date.toLocaleDateString()
}

function startCooldownInterval(recordId) {
  const interval = setInterval(() => {
    cooldowns[recordId]--
    if (cooldowns[recordId] <= 0) {
      delete cooldowns[recordId]
      clearInterval(interval)
      intervals.splice(intervals.indexOf(interval), 1)
    }
  }, 1000)
  intervals.push(interval)
}

function sendReminder(record) {
  const memberName = getMemberName(record.memberId)
  const bookTitle = getBookTitle(record.bookId)
  notifStore.sendManualReminder(record.memberId, record.bookId, memberName, bookTitle)
  toast.value = `Reminder sent to ${memberName}`
  setTimeout(() => { toast.value = '' }, 3000)

  cooldowns[record.id] = 60
  startCooldownInterval(record.id)
}
</script>

<style scoped>
.page-subtitle { font-size: 0.9rem; color: var(--text-light); margin-top: 4px; }

.toast {
  position: fixed; top: 80px; right: 24px; z-index: 1100;
  background: var(--success); color: #fff;
  padding: 12px 20px; border-radius: var(--radius);
  box-shadow: var(--shadow-lg); font-size: 0.9rem; font-weight: 500;
  animation: slideIn 0.3s ease; cursor: pointer;
}
.toast-icon { margin-right: 6px; }
@keyframes slideIn { from { opacity: 0; transform: translateX(20px); } to { opacity: 1; transform: translateX(0); } }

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
.search-box { position: relative; flex: 1; min-width: 260px; }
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
  transition: all var(--transition); display: flex; align-items: center; gap: 6px;
}
.filter-tab:hover { color: var(--text); }
.filter-tab.active { background: var(--bg-card); color: var(--primary); box-shadow: var(--shadow-sm); }
.filter-count {
  background: var(--danger); color: #fff; font-size: 0.65rem;
  padding: 1px 6px; border-radius: 10px; font-weight: 700;
}

.empty-card { padding: 8px; }

.reminders-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(340px, 1fr)); gap: 16px; }
.reminder-card { padding: 16px; display: flex; flex-direction: column; gap: 14px; transition: all var(--transition); position: relative; }
.reminder-card:hover { transform: translateY(-3px); box-shadow: var(--shadow-md); }
.reminder-card.card-overdue { border-left: 4px solid var(--danger); }
.reminder-card.card-due-soon { border-left: 4px solid var(--warning); }

.reminder-top { display: flex; gap: 14px; }
.reminder-thumb {
  width: 48px; height: 64px; border-radius: 5px; flex-shrink: 0;
  display: flex; align-items: center; justify-content: center;
  box-shadow: var(--shadow-sm);
}
.reminder-thumb-letter { font-size: 1.2rem; font-weight: 800; color: #fff; text-shadow: 0 2px 8px rgba(0,0,0,0.25); }
.reminder-main { flex: 1; min-width: 0; }
.reminder-title { font-size: 0.93rem; font-weight: 700; }
.reminder-code { font-size: 0.72rem; color: var(--text-light); font-family: monospace; margin-top: 1px; }
.reminder-member {
  display: flex; align-items: center; gap: 8px;
  margin-top: 8px; padding-top: 8px; border-top: 1px dashed var(--border);
}
.member-avatar {
  width: 30px; height: 30px; border-radius: 50%; flex-shrink: 0;
  color: #fff; display: flex; align-items: center; justify-content: center;
  font-weight: 700; font-size: 0.7rem;
}
.reminder-member div { display: flex; flex-direction: column; }
.member-name { font-weight: 600; font-size: 0.82rem; }
.member-code { font-size: 0.68rem; color: var(--text-light); font-family: monospace; }

.reminder-progress .progress-track { height: 6px; border-radius: 3px; background: var(--bg); overflow: hidden; }
.progress-fill { height: 100%; border-radius: 3px; background: var(--success); transition: width 0.4s ease; }
.progress-fill.fill-warning { background: var(--warning); }
.progress-fill.fill-danger { background: var(--danger); }
.progress-labels { display: flex; justify-content: space-between; margin-top: 5px; font-size: 0.68rem; color: var(--text-light); }
.progress-now { font-weight: 700; }

.reminder-foot {
  display: flex; align-items: flex-end; justify-content: space-between; gap: 12px;
  padding-top: 12px; border-top: 1px solid var(--border-light);
}
.reminder-due { display: flex; flex-direction: column; align-items: flex-start; gap: 4px; }
.due-label { font-size: 0.66rem; text-transform: uppercase; letter-spacing: 0.04em; color: var(--text-light); font-weight: 700; }
.due-date { font-size: 0.95rem; }
.text-danger { color: var(--danger); }
.reminder-action { display: flex; flex-direction: column; align-items: flex-end; gap: 6px; }
.last-reminded { font-size: 0.7rem; color: var(--info); font-style: italic; }
.last-reminded.never { color: var(--text-light); font-style: normal; }
.btn-remind { white-space: nowrap; }

@media (max-width: 600px) {
  .stat-chips { flex-direction: column; }
  .reminders-grid { grid-template-columns: 1fr; }
}
</style>