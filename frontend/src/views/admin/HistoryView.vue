<template>
  <div class="page-container">
    <div class="page-header">
      <div>
        <h2 class="page-title">Activity History</h2>
        <p class="page-subtitle">A complete audit trail of library activity</p>
      </div>
    </div>

    <div class="stat-chips">
      <div class="stat-chip">
        <span class="stat-chip-value">{{ totalCount }}</span>
        <span class="stat-chip-label">Total activities</span>
      </div>
      <div class="stat-chip">
        <span class="stat-chip-value">{{ countType('ISSUE') }}</span>
        <span class="stat-chip-label">Books issued</span>
      </div>
      <div class="stat-chip">
        <span class="stat-chip-value">{{ countType('RETURN') }}</span>
        <span class="stat-chip-label">Books returned</span>
      </div>
      <div class="stat-chip">
        <span class="stat-chip-value">{{ countType('FINE_PAYMENT') }}</span>
        <span class="stat-chip-label">Fine payments</span>
      </div>
    </div>

    <div class="toolbar">
      <div class="search-box">
        <svg class="search-icon" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="11" cy="11" r="8" /><path d="M21 21l-4.35-4.35" /></svg>
        <input v-model="search" type="text" class="search-input" placeholder="Search by book, member, code, or details…" />
        <button v-if="search" class="search-clear" @click="search = ''">✕</button>
      </div>
      <div class="filter-tabs">
        <button class="filter-tab" :class="{ active: typeFilter === '' }" @click="typeFilter = ''">All</button>
        <button class="filter-tab" :class="{ active: typeFilter === 'ISSUE' }" @click="typeFilter = 'ISSUE'">Issued</button>
        <button class="filter-tab" :class="{ active: typeFilter === 'RETURN' }" @click="typeFilter = 'RETURN'">Returned</button>
        <button class="filter-tab" :class="{ active: typeFilter === 'RENEWAL' }" @click="typeFilter = 'RENEWAL'">Renewed</button>
        <button class="filter-tab" :class="{ active: typeFilter === 'FINE_PAYMENT' }" @click="typeFilter = 'FINE_PAYMENT'">Fines</button>
        <button class="filter-tab" :class="{ active: typeFilter === 'reminder_sent' }" @click="typeFilter = 'reminder_sent'">Reminders</button>
      </div>
    </div>

    <div v-if="filteredLogs.length === 0" class="card empty-card">
      <div class="empty-state">
        <div class="empty-state-icon">📋</div>
        <p class="empty-state-text">No activity found</p>
        <p class="empty-state-sub">{{ search || typeFilter ? 'Try adjusting filters.' : 'Activities will appear here as they happen.' }}</p>
      </div>
    </div>

    <div v-else class="timeline">
      <div v-for="log in filteredLogs" :key="log.id" class="tl-item">
        <div class="tl-icon" :style="{ background: typeColor(log.type) }">
          <span>{{ typeIcon(log.type) }}</span>
        </div>
        <div class="tl-content card">
          <div class="tl-head">
            <span class="badge" :class="typeBadgeClass(log.type)">{{ typeLabel(log.type) }}</span>
            <span class="tl-time">{{ formatDateTime(log.timestamp) }}</span>
          </div>
          <p class="tl-details" :class="getLogDetailsClass(log)">{{ log.details }}</p>
          <div class="tl-entities">
            <span v-if="logBook(log) && !detailsMentions(log, logBook(log).title)" class="tl-entity">
              <span class="entity-ico">📖</span> {{ logBook(log).title }}<span v-if="log.bookCode" class="entity-code">{{ log.bookCode }}</span>
            </span>
            <span v-if="logMember(log) && !detailsMentions(log, logMember(log).name)" class="tl-entity">
              <span class="entity-ico">👤</span> {{ logMember(log).name }}<span v-if="log.memberCode" class="entity-code">{{ log.memberCode }}</span>
            </span>
          </div>
        </div>
      </div>
    </div>

    <div class="pagination" v-if="totalCount > pageSize">
      <button class="btn btn-ghost btn-sm" :disabled="currentPage <= 1" @click="changePage(currentPage - 1)">← Prev</button>
      <span class="page-info">Page {{ currentPage }} of {{ totalPages }}</span>
      <button class="btn btn-ghost btn-sm" :disabled="currentPage >= totalPages" @click="changePage(currentPage + 1)">Next →</button>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useActivityLogStore } from '../../stores/activityLog'
import { useActivityLabels } from '../../composables/useActivityLabels'
import { useDateFormatting } from '../../composables/useDateFormatting'
import { useBookStore } from '../../stores/books'
import { useAuthStore } from '../../stores/auth'

const activityLog = useActivityLogStore()
const bookStore = useBookStore()
const authStore = useAuthStore()
const { getActivityBadgeClass, getActivityLabel, getDetailsClass } = useActivityLabels()
const { formatDate, formatTime } = useDateFormatting()

const search = ref('')
const typeFilter = ref('')
const currentPage = ref(1)
const pageSize = 50
const totalCount = ref(0)

onMounted(async () => {
  await loadPage(1)
})

async function loadPage(page) {
  const skip = (page - 1) * pageSize
  const result = await activityLog.fetchLogs(skip, pageSize)
  totalCount.value = result?.total || activityLog.logs.length
  currentPage.value = page
}

async function changePage(page) {
  await loadPage(page)
  window.scrollTo({ top: 0, behavior: 'smooth' })
}

const totalPages = computed(() => Math.ceil(totalCount.value / pageSize))
const filteredLogs = computed(() => activityLog.getFilteredLogs(search.value, typeFilter.value))

function countType(type) {
  return activityLog.logs.filter(l => (l.type || '').toLowerCase() === type.toLowerCase()).length
}

function typeBadgeClass(type) { return getActivityBadgeClass(type) }
function typeLabel(type) { return getActivityLabel(type) }
function getLogDetailsClass(log) { return getDetailsClass(log) }

function typeIcon(type) {
  const t = (type || '').toLowerCase()
  const map = {
    issue: '📤', issued: '📤',
    return: '📥', returned: '📥',
    renewal: '🔄', renewed: '🔄',
    fine_payment: '💳',
    reminder_sent: '🔔',
  }
  return map[t] || '📌'
}

function typeColor(type) {
  const t = (type || '').toLowerCase()
  const map = {
    issue: '#2563eb', issued: '#2563eb',
    return: '#16a34a', returned: '#16a34a',
    renewal: '#7c3aed', renewed: '#7c3aed',
    fine_payment: '#d97706',
    reminder_sent: '#0891b2',
  }
  return map[t] || '#64748b'
}

function formatDateTime(ts) {
  if (!ts) return ''
  return `${formatDate(ts)} · ${formatTime(ts)}`
}

function logBook(log) {
  if (log.bookTitle) return { title: log.bookTitle }
  if (!log.bookCode) return null
  return bookStore.getBookByCode(log.bookCode) || null
}

function logMember(log) {
  if (log.memberName) return { name: log.memberName }
  if (!log.memberCode) return null
  return authStore.getMemberByCode(log.memberCode) || null
}

function detailsMentions(log, text) {
  if (!text || !log.details) return false
  return log.details.toLowerCase().includes(String(text).toLowerCase())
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

.toolbar { display: flex; gap: 12px; margin-bottom: 20px; flex-wrap: wrap; align-items: center; }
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

.filter-tabs { display: flex; gap: 4px; background: var(--bg); border-radius: var(--radius); padding: 3px; flex-wrap: wrap; }
.filter-tab {
  padding: 6px 12px; border-radius: var(--radius-sm);
  font-size: 0.8rem; font-weight: 500;
  color: var(--text-secondary); background: transparent;
  transition: all var(--transition);
}
.filter-tab:hover { color: var(--text); }
.filter-tab.active { background: var(--bg-card); color: var(--primary); box-shadow: var(--shadow-sm); }

.empty-card { padding: 8px; }

.timeline { position: relative; margin-left: 8px; }
.timeline::before {
  content: ''; position: absolute; left: 22px; top: 8px; bottom: 8px;
  width: 2px; background: var(--border);
}
.tl-item { display: flex; gap: 18px; margin-bottom: 14px; position: relative; }
.tl-icon {
  width: 46px; height: 46px; border-radius: 50%; flex-shrink: 0; z-index: 1;
  display: flex; align-items: center; justify-content: center;
  font-size: 1.1rem; box-shadow: 0 2px 8px rgba(0,0,0,0.15);
}
.tl-content { flex: 1; padding: 14px 18px; transition: all var(--transition); }
.tl-content:hover { box-shadow: var(--shadow-md); transform: translateY(-1px); }
.tl-head { display: flex; align-items: center; justify-content: space-between; gap: 12px; margin-bottom: 8px; }
.tl-time { font-size: 0.75rem; color: var(--text-light); white-space: nowrap; }
.tl-details { font-size: 0.88rem; color: var(--text-secondary); line-height: 1.5; }
.tl-details.text-danger { color: var(--danger); }
.tl-details.text-primary { color: var(--primary); }
.tl-entities { display: flex; gap: 16px; margin-top: 10px; flex-wrap: wrap; }
.tl-entity {
  display: inline-flex; align-items: center; gap: 6px;
  font-size: 0.8rem; font-weight: 500; color: var(--text);
  background: var(--bg); padding: 4px 10px; border-radius: 6px;
}
.entity-ico { font-size: 0.9rem; }
.entity-code { font-size: 0.7rem; color: var(--text-light); font-family: monospace; }

.pagination {
  display: flex; align-items: center; justify-content: center; gap: 16px;
  padding: 18px 0 8px;
}
.page-info { font-size: 0.85rem; color: var(--text-secondary); }

@media (max-width: 600px) {
  .stat-chips { flex-direction: column; }
  .tl-item { gap: 12px; }
  .timeline::before { left: 20px; }
}
</style>