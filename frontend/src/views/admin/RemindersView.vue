<template>
  <div class="page-container">
    <div v-if="toast" class="toast" @click="toast = ''">
      <span class="toast-icon">✅</span> {{ toast }}
    </div>

    <div class="page-header">
      <h2 class="page-title">Reminders</h2>
      <span class="badge badge-primary">{{ filteredRecords.length }} loan{{ filteredRecords.length !== 1 ? 's' : '' }}</span>
    </div>

    <div class="toolbar">
      <input v-model="search" type="text" class="form-input toolbar-search" placeholder="Search by book title or member name..." />
      <div class="filter-tabs">
        <button class="filter-tab" :class="{ active: statusFilter === 'all' }" @click="statusFilter = 'all'">All</button>
        <button class="filter-tab" :class="{ active: statusFilter === 'overdue' }" @click="statusFilter = 'overdue'">
          Overdue <span v-if="overdueCount > 0" class="filter-count">{{ overdueCount }}</span>
        </button>
        <button class="filter-tab" :class="{ active: statusFilter === 'active' }" @click="statusFilter = 'active'">Active</button>
      </div>
    </div>

    <div class="card">
      <div class="table-container">
        <table>
          <thead>
            <tr>
              <th>Book Title</th>
              <th>Member</th>
              <th>Due Date</th>
              <th>Status</th>
              <th>Last Reminded</th>
              <th>Action</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="record in filteredRecords" :key="record.id" :class="{ 'row-overdue': isOverdue(record) }">
              <td>
                <div class="book-cell">
                  <div class="book-thumb" :style="{ background: getBook(record.bookId)?.coverColor }">
                    {{ getBook(record.bookId)?.title?.[0] }}
                  </div>
                  <div>
                    <span class="font-medium">{{ getBookTitle(record.bookId) }}</span>
                    <span class="text-light">{{ getBook(record.bookId)?.uniqueCode }}</span>
                  </div>
                </div>
              </td>
              <td>
                <div class="member-cell">
                  <div class="member-avatar-sm">{{ getMemberName(record.memberId)[0] }}</div>
                  <div>
                    <span class="font-medium">{{ getMemberName(record.memberId) }}</span>
                    <span class="text-light">{{ getMemberCode(record.memberId) }}</span>
                  </div>
                </div>
              </td>
              <td>
                <span class="due-date" :class="{ 'text-danger': isOverdue(record) }">{{ formatDate(record.dueDate) }}</span>
              </td>
              <td>
                <span v-if="isOverdue(record)" class="badge badge-danger">
                  Overdue by {{ calculateDelay(record) }}d
                </span>
                <span v-else-if="isDueSoon(record)" class="badge badge-warning">Due Soon</span>
                <span v-else class="badge badge-info">Active</span>
              </td>
              <td>
                <span v-if="getLastReminder(record)" class="last-reminded">
                  {{ formatReminderTime(getLastReminder(record)) }}
                </span>
                <span v-else class="text-light">Never</span>
              </td>
              <td>
                <button
                  class="btn btn-sm"
                  :class="cooldowns[record.id] ? 'btn-outline' : 'btn-warning'"
                  :disabled="cooldowns[record.id]"
                  @click="sendReminder(record)"
                >
                  <span v-if="cooldowns[record.id]">⏳ {{ cooldowns[record.id] }}s</span>
                  <span v-else>🔔 Remind</span>
                </button>
              </td>
            </tr>
            <tr v-if="filteredRecords.length === 0">
              <td colspan="6">
                <div class="empty-state">
                  <div class="empty-state-icon">🔔</div>
                  <p class="empty-state-text">No loans found</p>
                  <p class="empty-state-sub">{{ search || statusFilter !== 'all' ? 'Try adjusting filters.' : 'All books are returned.' }}</p>
                </div>
              </td>
            </tr>
          </tbody>
        </table>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, reactive, onMounted, onUnmounted } from 'vue'
import { useAuthStore } from '../../stores/auth'
import { useBookStore } from '../../stores/books'
import { useBorrowStore } from '../../stores/borrows'
import { useNotificationStore } from '../../stores/notifications'
import { useLoanHelpers } from '../../composables/useLoanHelpers'
import { useLookupHelpers } from '../../composables/useLookupHelpers'
import { useDateFormatting } from '../../composables/useDateFormatting'

const auth = useAuthStore()
const bookStore = useBookStore()
const borrowStore = useBorrowStore()
const notifStore = useNotificationStore()
const { isOverdue, isDueSoon } = useLoanHelpers()
const { getBook, getBookTitle, getMemberName, getMemberCode } = useLookupHelpers()
const { formatDate: formatDateHelper } = useDateFormatting()

const toast = ref('')
const search = ref('')
const statusFilter = ref('all')
const cooldowns = reactive({})
const intervals = []

const allActiveRecords = computed(() => borrowStore.getAllActiveRecords())

const overdueCount = computed(() => allActiveRecords.value.filter(r => isOverdue(r)).length)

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
  borrowStore.getAllActiveRecords()
  
  // Restore active cooldowns across page refreshes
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
  // Clear all timers to prevent leaks
  intervals.forEach(id => clearInterval(id))
})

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
.toast {
  position: fixed; top: 80px; right: 24px; z-index: 1100;
  background: var(--success); color: #fff;
  padding: 12px 20px; border-radius: var(--radius);
  box-shadow: var(--shadow-lg); font-size: 0.9rem; font-weight: 500;
  animation: slideIn 0.3s ease; cursor: pointer;
}
.toast-icon { margin-right: 6px; }
@keyframes slideIn { from { opacity: 0; transform: translateX(20px); } to { opacity: 1; transform: translateX(0); } }

.toolbar { display: flex; gap: 12px; margin-bottom: 16px; flex-wrap: wrap; align-items: center; }
.toolbar-search { flex: 1; min-width: 280px; }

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

.book-cell { display: flex; align-items: center; gap: 10px; }
.book-thumb {
  width: 34px; height: 44px; border-radius: 4px;
  display: flex; align-items: center; justify-content: center;
  color: #fff; font-weight: 700; font-size: 0.8rem; flex-shrink: 0;
}
.member-cell { display: flex; align-items: center; gap: 8px; }
.member-avatar-sm {
  width: 30px; height: 30px; border-radius: 50%;
  background: var(--primary); color: #fff;
  display: flex; align-items: center; justify-content: center;
  font-weight: 700; font-size: 0.7rem; flex-shrink: 0;
}
.font-medium { font-weight: 500; }
.text-light { display: block; font-size: 0.72rem; color: var(--text-light); }
.text-danger { color: var(--danger); }
.due-date { font-size: 0.88rem; }
.last-reminded { font-size: 0.8rem; color: var(--info); font-style: italic; }
.row-overdue { background: rgba(220, 38, 38, 0.03); }
</style>
