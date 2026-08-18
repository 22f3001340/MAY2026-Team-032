<template>
  <div class="page-container">
    <div class="page-header">
      <h2 class="page-title">Admin Dashboard</h2>
    </div>

    <div class="stats-grid">
      <StatsCard label="Total Books" :value="bookStore.totalBooks" icon="📚" color="#2563eb" />
      <StatsCard label="Available" :value="bookStore.availableBooks" icon="✅" color="#16a34a" />
      <StatsCard label="Issued Out" :value="bookStore.issuedBooks" icon="📤" color="#d97706" />
      <StatsCard label="Total Members" :value="auth.allMembers.length" icon="👥" color="#8b5cf6" />
      <StatsCard label="Active Loans" :value="allActiveRecords.length" icon="📖" color="#0891b2" />
      <StatsCard label="Overdue" :value="overdueRecords.length" icon="⚠️" color="#dc2626" />
      <StatsCard label="Pending Renewals" :value="pendingRenewals.length" icon="🔄" color="#f59e0b" />
      <StatsCard label="Total Fines" :value="'Rs.' + totalFines" icon="💰" color="#7c3aed" />
    </div>

    <div class="dashboard-grid">
      <div class="card">
        <div class="card-header">
          <h3 class="card-title">Book Catalogue</h3>
          <router-link to="/admin/catalogue" class="btn btn-ghost btn-sm">View All →</router-link>
        </div>
        <div class="table-container">
          <table>
            <thead>
              <tr>
                <th>Title</th>
                <th>Section</th>
                <th>Shelf</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              <tr v-for="book in bookStore.books.slice(0, 6)" :key="book.id">
                <td><span class="font-medium">{{ book.title }}</span></td>
                <td>{{ book.section }}</td>
                <td>{{ book.shelfNo }}</td>
                <td>
                  <span :class="book.availableCopies > 0 ? 'badge badge-success' : 'badge badge-danger'">
                    {{ book.availableCopies > 0 ? 'Available' : 'Issued' }}
                  </span>
                </td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>

      <div class="dashboard-grid-inner">
        <div class="card">
          <div class="card-header">
            <h3 class="card-title">Pending Renewals</h3>
            <router-link to="/admin/renewals" class="btn btn-ghost btn-sm">View All →</router-link>
          </div>
          <div v-if="pendingRenewals.length === 0" class="empty-state">
            <p class="empty-state-text">No pending renewals</p>
          </div>
          <div v-else class="card-list">
            <div v-for="r in pendingRenewals.slice(0, 4)" :key="r.id" class="list-item">
              <div>
                <span class="list-item-title">{{ getBookTitle(r.bookId) }}</span>
                <span class="list-item-sub">by {{ getMemberName(r.memberId) }}</span>
              </div>
              <span class="badge badge-warning">Pending</span>
            </div>
          </div>
        </div>

        <div class="card">
          <div class="card-header">
            <h3 class="card-title">Active & Overdue Loans</h3>
            <router-link to="/admin/reminders" class="btn btn-ghost btn-sm">View All →</router-link>
          </div>
          <div v-if="allActiveRecords.length === 0" class="empty-state">
            <p class="empty-state-text">No active loans</p>
          </div>
          <div v-else class="card-list">
            <div v-for="record in allActiveRecords.slice(0, 4)" :key="record.id" class="list-item">
              <div class="loan-info">
                <span class="list-item-title">{{ getBookTitle(record.bookId) }}</span>
                <span class="list-item-sub">
                  {{ getMemberName(record.memberId) }} · Due: {{ formatDate(record.dueDate) }}
                  <span v-if="isOverdue(record)"> · {{ borrowStore.calculateOverdueDays(record.dueDate) }}d overdue</span>
                </span>
              </div>
              <div class="loan-actions">
                <span :class="isOverdue(record) ? 'badge badge-danger' : isDueSoon(record) ? 'badge badge-warning' : 'badge badge-info'">
                  {{ isOverdue(record) ? 'Overdue' : isDueSoon(record) ? 'Due Soon' : 'Active' }}
                </span>
              </div>
            </div>
          </div>
        </div>

        <div class="card">
          <div class="card-header">
            <h3 class="card-title">Quick Actions</h3>
          </div>
          <div class="quick-actions">
            <router-link to="/admin/catalogue" class="quick-action">
              <span class="quick-action-icon">📚</span><span>Catalogue</span>
            </router-link>
            <router-link to="/admin/issue" class="quick-action">
              <span class="quick-action-icon">📤</span><span>Issue Book</span>
            </router-link>
            <router-link to="/admin/returns" class="quick-action">
              <span class="quick-action-icon">📥</span><span>Return Book</span>
            </router-link>
            <router-link to="/admin/history" class="quick-action">
              <span class="quick-action-icon">🕐</span><span>History</span>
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
import { useLoanHelpers } from '../../composables/useLoanHelpers'
import { useLookupHelpers } from '../../composables/useLookupHelpers'

const auth = useAuthStore()
const bookStore = useBookStore()
const borrowStore = useBorrowStore()
const { isOverdue, isDueSoon } = useLoanHelpers()
const { getBookTitle, getMemberName } = useLookupHelpers()

onMounted(async () => {
  await borrowStore.fetchAllBorrows()
})

const pendingRenewals = computed(() => borrowStore.getPendingRenewals())
const overdueRecords = computed(() => borrowStore.getAllOverdueRecords())
const allActiveRecords = computed(() => borrowStore.getAllActiveRecords())
const totalFines = computed(() => borrowStore.records.reduce((sum, r) => sum + (r.fineAmount || 0), 0))

function formatDate(dateStr) {
  if (!dateStr) return '—'
  const date = new Date(dateStr)
  return date.toLocaleDateString('en-GB', { day: '2-digit', month: 'short', year: 'numeric' })
}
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
.list-item-title { display: block; font-weight: 500; font-size: 0.88rem; }
.list-item-sub { display: block; font-size: 0.75rem; color: var(--text-light); margin-top: 2px; }
.font-medium { font-weight: 500; }

.quick-actions {
  display: grid; grid-template-columns: repeat(2, 1fr);
  gap: 10px; padding: 16px 20px;
}
.quick-action {
  display: flex; flex-direction: column; align-items: center; gap: 6px;
  padding: 14px 10px; border-radius: var(--radius);
  background: var(--bg); font-size: 0.82rem; font-weight: 500;
  color: var(--text-secondary); transition: all var(--transition);
}
.quick-action:hover { background: var(--primary-light); color: var(--primary); }
.quick-action-icon { font-size: 1.3rem; }

@media (max-width: 1024px) { .dashboard-grid { grid-template-columns: 1fr; } }
</style>
