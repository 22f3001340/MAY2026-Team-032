<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">Dashboard</h2>
    </div>

    <div class="stats-grid">
      <StatsCard label="Active Borrowings" :value="activeRecords.length" icon="📖" color="#2563eb" />
      <StatsCard label="Due Soon" :value="dueSoonRecords.length" icon="⏰" color="#d97706" />
      <StatsCard label="Overdue" :value="overdueRecords.length" icon="⚠️" color="#dc2626" />
      <StatsCard label="Total Borrowed" :value="totalBorrowed" icon="📚" color="#8b5cf6" />
      <StatsCard label="Unread Alerts" :value="unreadCount" icon="🔔" color="#0891b2" />
      <StatsCard label="Total Fines" :value="'Rs.' + memberFines" icon="💰" color="#7c3aed" />
    </div>

    <div class="dashboard-grid">
      <div class="card">
        <div class="card-header">
          <h3 class="card-title">My Active Borrowings</h3>
          <router-link to="/user/active" class="btn btn-ghost btn-sm">View All →</router-link>
        </div>
        <div v-if="activeRecords.length === 0" class="empty-state">
          <p class="empty-state-text">No active borrowings</p>
          <router-link to="/user/catalogue" class="btn btn-primary btn-sm" style="margin-top: 8px;">Browse Books</router-link>
        </div>
        <div v-else class="card-list">
          <div v-for="record in activeRecords.slice(0, 5)" :key="record.id" class="list-item">
            <div class="list-item-left">
              <div class="list-thumb" :style="{ background: getBook(record.bookId)?.coverColor }">{{ getBook(record.bookId)?.title?.[0] }}</div>
              <div>
                <span class="list-item-title">{{ getBook(record.bookId)?.title }}</span>
                <span class="list-item-sub">Due: {{ formatDate(record.dueDate) }} · {{ getBook(record.bookId)?.section }}</span>
              </div>
            </div>
            <span :class="isOverdue(record) ? 'badge badge-danger' : isDueSoon(record) ? 'badge badge-warning' : 'badge badge-info'">
              {{ isOverdue(record) ? 'Overdue' : isDueSoon(record) ? 'Due Soon' : 'Active' }}
            </span>
          </div>
        </div>
      </div>

      <div class="dashboard-grid-inner">
        <div v-if="dueSoonRecords.length > 0" class="card due-soon-card">
          <div class="card-header">
            <h3 class="card-title">⏰ Due Soon</h3>
          </div>
          <div class="card-list">
            <div v-for="record in dueSoonRecords" :key="record.id" class="list-item">
              <div>
                <span class="list-item-title">{{ getBook(record.bookId)?.title }}</span>
                <span class="list-item-sub">Due: {{ formatDate(record.dueDate) }}</span>
              </div>
              <router-link to="/user/renew" class="btn btn-warning btn-sm">Renew</router-link>
            </div>
          </div>
        </div>

        <div class="card">
          <div class="card-header">
            <h3 class="card-title">Quick Actions</h3>
          </div>
          <div class="quick-actions">
            <router-link to="/user/catalogue" class="quick-action">
              <span class="quick-action-icon">📚</span><span>Browse Books</span>
            </router-link>
            <router-link to="/user/active" class="quick-action">
              <span class="quick-action-icon">📖</span><span>My Loans</span>
            </router-link>
            <router-link to="/user/renew" class="quick-action">
              <span class="quick-action-icon">🔄</span><span>Renew</span>
            </router-link>
            <router-link to="/user/notifications" class="quick-action">
              <span class="quick-action-icon">🔔</span>
              <span>Alerts {{ unreadCount > 0 ? `(${unreadCount})` : '' }}</span>
            </router-link>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted } from 'vue'
import StatsCard from '../../components/common/StatsCard.vue'
import { useAuthStore } from '../../stores/auth'
import { useBookStore } from '../../stores/books'
import { useBorrowStore } from '../../stores/borrows'
import { useNotificationStore } from '../../stores/notifications'
import { useLoanHelpers } from '../../composables/useLoanHelpers'
import { useLookupHelpers } from '../../composables/useLookupHelpers'

const auth = useAuthStore()
const bookStore = useBookStore()
const borrowStore = useBorrowStore()
const notifStore = useNotificationStore()
const { isOverdue, isDueSoon } = useLoanHelpers()
const { getBook } = useLookupHelpers()

const userId = computed(() => auth.currentUser?.id)
function getUpcomingBorrows() {
  const active = borrowStore.getActiveRecords(userId.value)
  return active.sort((a, b) => new Date(a.dueDate) - new Date(b.dueDate)).slice(0, 3)
}

function formatDate(dateStr) {
  if (!dateStr) return '—'
  const date = new Date(dateStr)
  return date.toLocaleDateString('en-GB', { day: '2-digit', month: 'short', year: 'numeric' })
}
const activeRecords = computed(() => borrowStore.getActiveRecords(userId.value))
const dueSoonRecords = computed(() => borrowStore.getDueSoonRecords(userId.value))
const overdueRecords = computed(() => borrowStore.getOverdueRecords(userId.value))
const totalBorrowed = computed(() => borrowStore.getMemberRecords(userId.value).length)
const memberFines = computed(() => borrowStore.getMemberRecords(userId.value).reduce((sum, r) => sum + (r.fineAmount || 0), 0))
const unreadCount = computed(() => notifStore.getUnreadCount(userId.value))

onMounted(async () => {
  notifStore.runDueSoonCheck()
  if (userId.value) {
    await borrowStore.fetchMemberBorrows(userId.value)
  }
})
</script>

<style scoped>
.dashboard-grid { display: grid; grid-template-columns: 1fr 1fr; gap: 20px; }
.dashboard-grid-inner { display: flex; flex-direction: column; gap: 20px; }
.card-header {
  display: flex; align-items: center; justify-content: space-between;
  padding: 16px 20px; border-bottom: 1px solid var(--border-light);
}
.card-title { font-size: 1rem; font-weight: 600; }
.card-list { padding: 4px 0; }
.list-item {
  display: flex; align-items: center; justify-content: space-between;
  padding: 10px 20px; border-bottom: 1px solid var(--border-light);
}
.list-item:last-child { border-bottom: none; }
.list-item-left { display: flex; align-items: center; gap: 12px; }
.list-thumb {
  width: 36px; height: 46px; border-radius: 4px;
  display: flex; align-items: center; justify-content: center;
  color: #fff; font-weight: 700; font-size: 0.85rem; flex-shrink: 0;
}
.list-item-title { display: block; font-weight: 500; font-size: 0.88rem; }
.list-item-sub { display: block; font-size: 0.75rem; color: var(--text-light); margin-top: 2px; }
.due-soon-card { border-left: 4px solid var(--warning); }
.quick-actions { display: grid; grid-template-columns: repeat(2, 1fr); gap: 10px; padding: 16px 20px; }
.quick-action {
  display: flex; flex-direction: column; align-items: center; gap: 6px;
  padding: 14px 10px; border-radius: var(--radius); background: var(--bg);
  font-size: 0.82rem; font-weight: 500; color: var(--text-secondary); transition: all var(--transition);
}
.quick-action:hover { background: var(--primary-light); color: var(--primary); }
.quick-action-icon { font-size: 1.3rem; }
@media (max-width: 1024px) { .dashboard-grid { grid-template-columns: 1fr; } }
</style>
