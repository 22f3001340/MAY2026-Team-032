<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">My Active Borrowings</h2>
    </div>
    <div v-if="activeRecords.length === 0" class="card">
      <div class="empty-state">
        <div class="empty-state-icon">📖</div>
        <p class="empty-state-text">No active borrowings</p>
        <router-link to="/user/catalogue" class="btn btn-primary btn-sm" style="margin-top: 8px;">Browse Books</router-link>
      </div>
    </div>

    <div v-else class="borrow-list">
      <div v-for="record in activeRecords" :key="record.id" class="borrow-item card">
        <div class="borrow-info">
          <div class="borrow-thumb" :style="{ background: bookColor(getBook(record.bookId)) }">
            {{ getBook(record.bookId)?.title?.[0] }}
          </div>
          <div class="borrow-details">
            <h4>{{ getBook(record.bookId)?.title }}</h4>
            <p class="borrow-meta">{{ getBook(record.bookId)?.uniqueCode }} · {{ getBook(record.bookId)?.section }} · Shelf {{ getBook(record.bookId)?.shelfNo }}</p>
            <p class="borrow-dates">Issued: {{ formatDate(record.issueDate) }} · Due: {{ formatDate(record.dueDate) }}</p>
            <div class="borrow-badges">
              <span :class="isOverdue(record) ? 'badge badge-danger' : isDueSoon(record) ? 'badge badge-warning' : 'badge badge-info'">
                {{ isOverdue(record) ? 'Overdue' : isDueSoon(record) ? 'Due Soon' : 'Active' }}
              </span>
              <span v-if="record.renewals > 0" class="badge badge-primary">Renewed {{ record.renewals }}x</span>
              <span v-if="isOverdue(record)" class="badge badge-danger">Fine: Rs.{{ borrowStore.calculateFine(record.dueDate) }}</span>
            </div>
          </div>
        </div>
        <div class="borrow-actions">
          <router-link to="/user/renew" class="btn btn-primary btn-sm">🔄 Renew</router-link>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useAuthStore } from '../../stores/auth'
import { useBorrowStore } from '../../stores/borrows'
import { useLoanHelpers } from '../../composables/useLoanHelpers'
import { useLookupHelpers } from '../../composables/useLookupHelpers'

const auth = useAuthStore()
const borrowStore = useBorrowStore()
const { isOverdue, isDueSoon } = useLoanHelpers()
const { getBook } = useLookupHelpers()

const activeRecords = computed(() => borrowStore.getActiveRecords(auth.currentUser?.id))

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
</script>

<style scoped>
.borrow-list { display: flex; flex-direction: column; gap: 12px; }
.borrow-item {
  display: flex; align-items: center; justify-content: space-between;
  padding: 18px 20px; gap: 16px; flex-wrap: wrap;
}
.borrow-info { display: flex; align-items: flex-start; gap: 14px; flex: 1; }
.borrow-thumb {
  width: 48px; height: 60px; border-radius: 4px;
  display: flex; align-items: center; justify-content: center;
  color: #fff; font-weight: 700; font-size: 1rem; flex-shrink: 0;
}
.borrow-details h4 { font-weight: 600; font-size: 0.95rem; }
.borrow-meta { font-size: 0.78rem; color: var(--text-light); margin-top: 2px; }
.borrow-dates { font-size: 0.82rem; color: var(--text-secondary); margin-top: 4px; }
.borrow-badges { display: flex; gap: 6px; margin-top: 6px; flex-wrap: wrap; }
</style>
