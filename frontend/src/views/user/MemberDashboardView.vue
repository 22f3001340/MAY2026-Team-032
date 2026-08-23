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
              <div class="list-thumb" :style="{ background: bookColor(getBook(record.bookId)) }">{{ getBook(record.bookId)?.title?.[0] }}</div>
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
            <router-link to="/user/chat" class="quick-action">
              <span class="quick-action-icon">🤖</span><span>AI Chat</span>
            </router-link>
          </div>
        </div>
      </div>
    </div>

    <!-- Item #6: Book Recommendations -->
    <div v-if="bookStore.recommendations.length > 0" class="card recommendations-card" style="margin-top: 20px;">
      <div class="card-header">
        <h3 class="card-title">✨ Recommended for You</h3>
        <span class="badge badge-primary">AI Picks</span>
      </div>
      <div class="recommendations-grid">
        <div v-for="book in bookStore.recommendations" :key="book.id" class="rec-book-card">
          <div class="rec-book-cover" :style="{ background: book.coverColor || '#4f46e5' }">
            {{ book.title?.[0] }}
          </div>
          <div class="rec-book-info">
            <span class="rec-book-title">{{ book.title }}</span>
            <span class="rec-book-author">{{ book.author }}</span>
            <span class="rec-book-section">{{ book.section }}</span>
            <span :class="book.availableCopies > 0 ? 'badge badge-success' : 'badge badge-danger'" style="font-size:0.65rem; margin-top: 4px;">
              {{ book.availableCopies > 0 ? `${book.availableCopies} available` : 'Unavailable' }}
            </span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, watchEffect } from 'vue'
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

function formatDate(dateStr) {
  if (!dateStr) return '—'
  const date = new Date(dateStr)
  return date.toLocaleDateString('en-GB', { day: '2-digit', month: 'short', year: 'numeric' })
}

function bookColor(book) {
  if (book?.coverColor) return book.coverColor
  const palette = ['#2563eb', '#7c3aed', '#0891b2', '#16a34a', '#d97706', '#dc2626', '#8b5cf6', '#db2777']
  let hash = 0
  const seed = book?.title || book?.uniqueCode || '?'
  for (let i = 0; i < seed.length; i++) hash = (hash * 31 + seed.charCodeAt(i)) >>> 0
  return palette[hash % palette.length]
}

const activeRecords = computed(() => borrowStore.getActiveRecords(userId.value))
const dueSoonRecords = computed(() => borrowStore.getDueSoonRecords(userId.value))
const overdueRecords = computed(() => borrowStore.getOverdueRecords(userId.value))
const totalBorrowed = computed(() => borrowStore.getMemberRecords(userId.value).length)
const memberFines = computed(() => borrowStore.getMemberRecords(userId.value).reduce((sum, r) => sum + (r.fineAmount || 0), 0))
const unreadCount = computed(() => notifStore.getUnreadCount(userId.value))

watchEffect(async () => {
  if (userId.value) {
    await borrowStore.fetchMemberBorrows(userId.value)
    await bookStore.fetchRecommendations()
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
.quick-actions { display: grid; grid-template-columns: repeat(3, 1fr); gap: 10px; padding: 16px 20px; }
.quick-action {
  display: flex; flex-direction: column; align-items: center; gap: 6px;
  padding: 14px 10px; border-radius: var(--radius); background: var(--bg);
  font-size: 0.82rem; font-weight: 500; color: var(--text-secondary); transition: all var(--transition);
}
.quick-action:hover { background: var(--primary-light); color: var(--primary); }
.quick-action-icon { font-size: 1.3rem; }

.recommendations-grid {
  display: grid; grid-template-columns: repeat(auto-fill, minmax(160px, 1fr));
  gap: 12px; padding: 16px 20px;
}
.rec-book-card {
  display: flex; flex-direction: column; gap: 10px; padding: 12px;
  border: 1px solid var(--border-light); border-radius: var(--radius);
  transition: all var(--transition); cursor: default;
}
.rec-book-card:hover { box-shadow: 0 4px 12px rgba(0,0,0,0.08); transform: translateY(-2px); }
.rec-book-cover {
  width: 100%; height: 90px; border-radius: 6px;
  display: flex; align-items: center; justify-content: center;
  color: #fff; font-weight: 700; font-size: 1.5rem;
}
.rec-book-info { display: flex; flex-direction: column; gap: 2px; }
.rec-book-title { font-weight: 600; font-size: 0.82rem; line-height: 1.3; }
.rec-book-author { font-size: 0.72rem; color: var(--text-secondary); }
.rec-book-section { font-size: 0.68rem; color: var(--text-light); }

@media (max-width: 1024px) { .dashboard-grid { grid-template-columns: 1fr; } }
@media (max-width: 640px) { .quick-actions { grid-template-columns: repeat(2, 1fr); } }
</style>

